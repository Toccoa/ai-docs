# 原文存档｜Investigating Test Overfitting on SWE-bench

> 来源：arXiv:2511.16858v2（cs.SE）　｜　日期：2025-11-20（v2 更新 2026-01-27）
> 原文链接：https://arxiv.org/abs/2511.16858
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Tests can be useful towards resolving issues on code repositories. However, relying too much on tests for issue resolution can lead to code that technically passes observed tests but actually misses important cases or even breaks functionality. This problem, called test overfitting, is exacerbated by the fact that issues usually lack readily executable tests. Instead, several issue resolution systems use tests auto-generated from issues, which may be imperfect. Some systems even iteratively refine code and tests jointly. This paper presents the first empirical study of test overfitting in this setting.
Keywords:
LLMs, SWE Patches, Reproduction Tests
1. Introduction
Issue resolution systems, which automatically resolve bug reports or feature requests in code repositories, are useful. They are also challenging to build, because issue descriptions tend to be informal and code repositories are often large and complex (Jimenez et al., 2024). Several issue resolution systems leverage tests: for code candidate selection in parallel inference scaling (Arora et al., 2024; Gao et al., 2025; Jain et al., 2025; Ruan et al., 2024; Xia et al., 2025; Zhang et al., 2025), code refinement in sequential inference scaling (Chen et al., 2024; Li et al., 2025b; Yang et al., 2024; Zhang et al., 2024), or both (Ehrlich et al., 2025; Li et al., 2025c). These systems rely upon the implicit premise that tests offer a reliable signal in this setting. Unfortunately, little is known about whether this premise holds. To the contrary, startling results in adjacent settings cast doubt upon it (Baker et al., 2025; Smith et al., 2015; Stroebl et al., 2024). Relying upon tests for issue resolution can cause test overfitting: generated code that narrowly passes the observed tests but breaks other functionality. This paper empirically investigates the problem of test overfitting in repository-level issue resolution, on benchmarks such as SWE-bench (Jimenez et al., 2024).
An issue resolution system takes an issue description
d
issue
d_{\textrm{issue}}
along with the original code
c
old
c_{\textrm{old}}
of a repository as input and produces modified code
c
new
c_{\textrm{new}}
as output. While many repositories come with regression tests
t
old
⊂
c
old
t_{\textrm{old}}\subset c_{\textrm{old}}
, those only test existing behavior, not the desired functionality of
d
issue
d_{\textrm{issue}}
. Instead, issue resolution systems are evaluated by running acceptance tests
t
gold
t_{\textrm{gold}}
on
c
new
c_{\textrm{new}}
. In SWE-bench,
t
gold
t_{\textrm{gold}}
is mined from issue-resolving pull requests (Jimenez et al., 2024). Since most open issues lack acceptance tests,
t
gold
t_{\textrm{gold}}
is not yet available during issue resolution — neither in practice nor in the benchmark. Therefore, several issue resolution systems instead generate surrogate tests
t
gen
t_{\textrm{gen}}
, based only on
d
issue
d_{\textrm{issue}}
and
c
old
c_{\textrm{old}}
. Since generated tests
t
gen
t_{\textrm{gen}}
are imperfect, over-relying on them risks test overfitting, where
c
new
c_{\textrm{new}}
passes
t
gen
t_{\textrm{gen}}
but fails the hidden
t
gold
t_{\textrm{gold}}
issue description
d
issue
d_{\textrm{issue}}

⬇
1 JSONField values are displayed as dict when readonly in the admin.
2 For example, {"foo": "bar"} would be displayed as {’foo’: ’bar’}.

code patch
c
new
c_{\textrm{new}}
without refinement

⬇
1 + elif isinstance(field, JSONField):
2 + return field.prepare_value(value)

observed generated test
t
gen
t_{\textrm{gen}}

⬇
1 value, disp = {"foo": "bar"}, ’{"foo": "bar"}’
2 self.assertEqual(
3 display_for_field(value, JSONField(), empty), disp)

code patch
c
new
′
c^{\prime}_{\textrm{new}}
with refinement

⬇
1 + elif isinstance(field, JSONField):
2 + try:
3 + return json.dumps(value)
4 + except (TypeError, ValueError):
5 + return empty_value_display

hidden golden test
t
gold
t_{\textrm{gold}}

⬇
1 for value, disp in [
2 ({’a’: {’b’: ’c’}}, ’{"a": {"b": "c"}}’),
3 ([’a’, ’b’], ’["a", "b"]’),
4 (’a’, ’"a"’),
5 ({(’a’, ’b’): ’c’}, "{(’a’, ’b’): ’c’}"), # Invalid JSON.
6 ]:
7 self.assertEqual(
8 display_for_field(value, JSONField(), empty), disp)
Figure 1. Test overfitting example on django__django-12308.
Figure 1 shows a concrete example. Based on the issue description
d
issue
d_{\textrm{issue}}
, an issue resolution system generates initial new code
c
new
c_{\textrm{new}}
and a reproduction test generator generates a test
t
gen
t_{\textrm{gen}}
. However,
c
new
c_{\textrm{new}}
fails on
t
gen
t_{\textrm{gen}}
, triggering code refinement based on observed test
t
gen
t_{\textrm{gen}}
. The refined code
c
new
′
c^{\prime}_{\textrm{new}}
passes
t
gen
t_{\textrm{gen}}
but overfits to it, since it fails other cases covered by the hidden golden test
t
gold
t_{\textrm{gold}}
This paper empirically investigates test overfitting in issue resolution using popular large-scale open-source repositories and issues. It was inspired by two earlier studies. The paper “Is the cure worse than the disease?” (Smith et al., 2015) demonstrated that test overfitting is a serious problem. But unlike our paper, it predated large language models (LLMs) and focused on student projects. The “Inference scaling FLaws” (Stroebl et al., 2024) paper found test overfitting to be a limiting factor for inference scaling in LLM-based code generation. But unlike our paper, it did not study repository-level tasks, nor did it explore test-based code refinement. Overall, while these papers highlighted the problem in adjacent settings, to our knowledge, ours is the first to explore it in the setting of LLM-based issue resolution.
Our empirical study answers three research questions:
•	RQ1. Do LLM-generated code patches c
new

c_{\textrm{new}}

overfit to tests t
gen

t_{\textrm{gen}}

generated using the same LLM?

•	RQ2. How does refining code c
new

c_{\textrm{new}}

based on observed tests t
gen

t_{\textrm{gen}}

affect test overfitting?

•	RQ3. If the hidden tests t
gold

t_{\textrm{gold}}

were revealed, would refining code based on them break other functionality?

Our experiments use two LLMs, Claude-3.7 Sonnet and GPT-4o. We use strong existing LLM-based systems as a starting point, obtaining the candidate code
c
new
c_{\textrm{new}}
from Agentless (Xia et al., 2025) and the surrogate test
t
gen
t_{\textrm{gen}}
from e-Otter++ (Ahmed et al., 2025). We extend these systems with a test-based code refinement loop that is representative of those found in recent work (Ehrlich et al., 2025; Li et al., 2025c; Li et al., 2025b; Li et al., 2025a). The experiments are based on the TDD-bench Verified (Ahmed et al., 2024) benchmark for test-driven development, which is derived from SWE-bench (Jimenez et al., 2024). TDD-bench Verified comprises challenging real-world Python issue resolution tasks. This paper makes the following contributions.
•	• It measures the degree of test overfitting by LLMs in repository-level issue resolution tasks.

•	• It describes techniques to reduce overfitting and reports how they impact both overfitting and performance.

•	• It also includes a limit study of how much an oracle with access to the hidden golden tests could help performance.

This paper demonstrates that test overfitting is a clear problem in modern LLM-based issue resolution systems. And unfortunately, while attempts to mitigate this overfitting do work to some extent, they also reduce effectiveness on the original task of issue resolution. Even if golden tests were available, refining code to pass them can still break other functionality. Overall, we caution against over-reliance on tests during code generation and hope to inspire future work in reducing test overfitting.
2. Background and Related Work
Test overfitting happens when an system generates code that passes observed tests but fails held-out hidden tests (Smith et al., 2015). Test overfitting is similar to overfitting a model to its training data, where the model performs worse on held-out test data; but note that in this work, we use only pre-trained LLMs without fine-tuning. Instead, test overfitting means that generated code
c
new
c_{\textrm{new}}
is too narrow to generalize to held-out tests
t
gold
t_{\textrm{gold}}
. Stroebl et al. report that this happens when a loop repeatedly generates code for the HumanEval or MBPP benchmarks until finding code that passes observed tests (Stroebl et al., 2024). Unlike Stroebl et al., we experiment with repository-level benchmarks and we also explore test-based code refinement loops.
SWE-bench is a benchmark where the input comprises an issue description
d
issue
d_{\textrm{issue}}
and the original code
c
old
c_{\textrm{old}}
of an entire repository before issue resolution and the output is repaired code
c
new
c_{\textrm{new}}
(Jimenez et al., 2024). Solutions are evaluated on whether
c
new
c_{\textrm{new}}
passes a held-out test set
t
gold
t_{\textrm{gold}}
. To emulate the real-world situation where issues do not come with readily executable tests, the benchmark does not make those held-out tests available to the issue resolution system. SWE-bench Verified is a subset of 500 high-quality SWE-bench instances, targeted by most issue resolution systems (Chowdhury et al., 2024). SWT-bench (Mündler et al., 2024) and TDD-Bench Verified (Ahmed et al., 2024) are reproduction test benchmarks derived from SWE-bench and SWE-Bench Verified.
Several issue resolution systems leverage generated tests
t
gen
t_{\textrm{gen}}
. CodeT generates many code candidates and many candidate tests, then uses a dual execution agreement to pick a single output code (Chen et al., 2023). Agentless generates up to 40 candidate codes for SWE-bench and generates a reproduction test, then uses the test to filter the candidate codes as part of code selection (Xia et al., 2025). S* (Li et al., 2025a), CodeMonkeys (Ehrlich et al., 2025), and InfCode (Li et al., 2025c) also generate both candidate codes and candidate tests, followed by a loop where the LLM improves the code based on the test and vice versa. These papers might suffer from test overfitting but do not study it.
Test overfitting is related to reward hacking, where a reward is a reinforcement-learning (RL) objective, and a hack finds a loop-hole for improving the reward while circumventing its intention. CURE uses RL to co-evolve an LLM to generate both code and white-box tests, and might be susceptible to test overfitting and reward hacking (Wang et al., 2025). Baker et al. found that RL to improve frontier LLMs for repository-level coding tasks can cause the reward hack of disabling tests instead of improving code (Baker et al., 2025).
3. Methodology
We assume a simple three-step pipeline for issue resolution.
1	(1) Run an off-the-shelf issue resolver (Agentless (Xia et al., 2025)) on d
issue

d_{\textrm{issue}}

and original code c
old

c_{\textrm{old}}

to obtain initial candidate code c
new

c_{\textrm{new}}

2	(2) Run an off-the-shelf reproduction test generator (e-Otter++ (Ahmed et al., 2025)) on d
issue

d_{\textrm{issue}}

and c
old

c_{\textrm{old}}

to obtain an initial candidate test t
gen

t_{\textrm{gen}}

3	(3) Run test-based code refinement (described below) on the initial c
new

c_{\textrm{new}}

and t
gen

t_{\textrm{gen}}

to obtain final candidate code c
new
′

c^{\prime}_{\textrm{new}}

After that, we can quantify test overfitting by checking which code (
c
new
c_{\textrm{new}}
or
c
new
′
c^{\prime}_{\textrm{new}}
) passes which tests (
t
gen
t_{\textrm{gen}}
t
gold
t_{\textrm{gold}}
, or
t
old
t_{\textrm{old}}
Since Agentless (Xia et al., 2025) and e-Otter++ (Ahmed et al., 2025) have been described in prior work, here we only briefly discuss characteristics salient to our paper. First, both Agentless and e-Otter++ internally employ some parallel inference scaling. In our pipeline, we only take the single final result selected by each system and feed it into our own test-based code refinement stage, which can be viewed as a form of sequential inference scaling. Second, both Agentless and e-Otter++ internally make use of regression tests
t
old
⊂
c
old
t_{\textrm{old}}\subset c_{\textrm{old}}
from the original code of the repository. This is a realistic reflection of how a human software engineer might consult regression tests when tackling an issue. At the same time, it only yields limited benefit, since existing tests
t
old
t_{\textrm{old}}
tend not to test the open issue
d
issue
d_{\textrm{issue}}

Figure 2. Overview of test-based code refinement.
Figure 2 shows our test-based code refinement approach. It starts with the initial candidate code
c
new
c_{\textrm{new}}
from Agentless and the initial candidate test
t
gen
t_{\textrm{gen}}
from e-Otter++. We execute the test on
c
old
c_{\textrm{old}}
and
c
new
c_{\textrm{new}}
. If the test goes from fail-to-pass, we immediately stop and declare success. Otherwise, we collect the execution logs from both test executions, the focal functions modified by
c
new
c_{\textrm{new}}
, and the test function
t
gen
t_{\textrm{gen}}
and provide them to an LLM-based critic. We ask the critic which part to modify (focal or test). Inspired by e-Otter++, we also collect additional information such as the buggy line, relevant issue line, and lookup function (the function the model wants to see to fix it). Then, we ask the LLM to modify the focal code or test, exposing the counterpart (e.g., for focal, the test) and additional information. After updating the code
c
new
c_{\textrm{new}}
or test
t
gen
t_{\textrm{gen}}
, if the test is still not fail-to-pass, we need to decide whether to stick with our initial code or test or update it with the recently generated code or test, even though the test is not fail-to-pass. To do this, we use a reward function to guide our decision:
𝑅𝑒𝑤𝑎𝑟𝑑
⁡
c
𝑜𝑙𝑑
c
𝑛𝑒𝑤
t
gen
=

\mathit{Reward}(c_{\mathit{old}},c_{\mathit{new}},t_{\textrm{gen}})\,=

𝑖𝑠𝐹𝑎𝑖𝑙

t
c
old
+

𝑖𝑠𝑃𝑎𝑠𝑠

t
c
new
+

𝑐𝑜𝑣𝑒𝑟𝑎𝑔𝑒

c
𝑜𝑙𝑑
c
𝑛𝑒𝑤
t
gen
\frac{1}{3}\mathit{isFail}(t,c_{\mathrm{old}})+\frac{1}{3}\mathit{isPass}(t,c_{\mathrm{new}})+\frac{1}{3}\mathit{coverage}(c_{\mathit{old}},c_{\mathit{new}},t_{\textrm{gen}})

In the reward function, the first two components are binary, but coverage can vary from 0 to 1. Since we know both the code patch and the test, we can compute how many deleted lines in
c
old
c_{\mathrm{old}}
and how many added lines in
c
new
c_{\mathrm{new}}
have been covered by the test. We divide the covered lines by the total number of added or deleted lines to compute coverage. If our new
⟨
c
𝑛𝑒𝑤
t
gen
⟩
\langle c_{\mathit{new}},t_{\textrm{gen}}\rangle
pair achieves a higher reward score than the previous one, we replace it with the new one. We repeat the improvement loop for at most 15 iterations if the observed test
t
gen
t_{\textrm{gen}}
does not change from fail to pass.
4. Results
The experiments in this paper are based on Agentless11 1 https://github.com/OpenAutoCoder/Agentless-generated code patches and e-Otter++22 2 https://zenodo.org/records/16755224-generated tests. Agentless was evaluated on SWE-bench Verified, and e-Otter++ was evaluated on TDD-Bench Verified, a subset of 449 instances from SWE-bench Verified. We evaluated on all 449 instances. Our primary metric is test overfitting rate. A code patch
c
new
c_{\textrm{new}}
is overfitting tests if it passes
t
new
t_{\textrm{new}}
but fails
t
gold
t_{\textrm{gold}}
or
t
old
t_{\textrm{old}}
. Dividing the number of instances where that happens by the total instances yields the overfitting rate.

Figure 3. How severe is test overfitting? (Claude-3.7-Sonnet)
Table 1. Test overfitting rate of automated issue resolution.
Model
Setup
# of
Sample
Resolved
Unresolved
%of
Overfitting
Claude-3.7-Sonnet
w/o Refinement
w/ Refinement
GPT-4o
w/o Refinement
w/ Refinement
4.1. Overfitting without Code Refinement (RQ1)
To quantify overfitting without refinement, we run the e-Otter++ generated tests
t
gen
t_{\textrm{gen}}
on Agentless code patches
c
new
c_{\textrm{new}}
and see how many pass. Figure 3 shows that with the Claude-3.7-Sonnet model, for 229 instances, the initial code passes the generated tests. Does this mean that the hidden golden tests
t
gold
t_{\textrm{gold}}
will pass on these patches? The answer is no. There are 50 instances where
t
gold
t_{\textrm{gold}}
failed, rendering them unresolved according to the benchmark. That means the overfitting rate among the 229 instances is
=
\frac{50}{229}=21.8\%
. For the GPT-4o model, the overfitting rate is 33.0%, even higher than the Claude-3.7-Sonnet model (see Table 1).
4.2. Overfitting with Code Refinement (RQ2)
Tests have been used to validate SWE-patches. What about using tests to improve patches at generation time? We apply the test-based code refinement loop from Section 3 to each of the 220 instances from Figure 3 where the initial code
c
new
c_{\textrm{new}}
failed the observed generated tests
t
gen
t_{\textrm{gen}}
. This yielded 22 instances where the refined code
c
new
′
c^{\prime}_{\textrm{new}}
passed the generated tests. Unfortunately, 14 out of the 22 fail the hidden tests
t
gold
t_{\textrm{gold}}
, increasing the overfitting. If we include these in our existing overfitted samples, the overfitting rate increases to
+
+
=
=
\frac{50\,+\,14}{229+22}=\frac{64}{251}=25.5\%
(see Table 1). GPT-4o experiences a similar increase in overfitting, indicating that it is difficult to improve code patches by exposing tests to LLMs.
In the above experiments, the refinement loop exposed the generated tests
t
gen
t_{\textrm{gen}}
and additional information to the LLMs. One idea to reduce overfitting might be to hide the tests and additional information, so the LLMs may not be able to trick the tests. Indeed, hiding the generated tests and revealing merely a pass/fail flag to the LLM causes a drop in agreement between code patches and generated tests. However, the number of instances passing the hidden tests
t
gold
t_{\textrm{gold}}
also goes down a bit. If we remove the additional information, it becomes more difficult for LLMs to overfit the patch. Unfortunately, we still see a high overfitting rate even after this intuitive overfitting reduction approach. The model can find a way by knowing that the existing test is not fail-to-pass (third row in Table 2). Note that this will not have any impact on instances that were already overfitted before the refinement.
Table 2. Test overfitting rate of repaired samples, and effect over hiding information to mitigate overfitting.
Model
Expose
Test
Augment
Prompt
# of
Sample
Resolved
Unresolved
%of
Overfitting
Claude-3.7 Sonnet
✓
✓
✗
✓
✗
✗
GPT-4o
✓
✓
✗
✓
✗
✗
Table 2 shows that exposing tests and prompt augmentation resolved 8 samples. Do all these 8 samples help us resolve additional instances? The answer is no. The initial code patch for one instance was already passing on the golden test. And besides these 8, there were 2 instances that went from resolved to non-resolved. So the net gain is +5 instead of +8. That indicates the actual gain from test-based refinement is less than the apparent gain.
4.3. Impact of Revealing Golden Tests (RQ3)
RQ3 asks what would happen if the test-based code refinement would not use imperfect generated tests
t
gen
t_{\textrm{gen}}
but rather golden tests
t
gold
t_{\textrm{gold}}
. This is a limit study, because in practice, issues do not usually come with oracular executable acceptance tests. Table 3 shows how much overfitting occurs in this setting. Here, the final determination of whether an instance is resolved is based on passing both golden tests
t
gold
t_{\textrm{gold}}
and a subset of regression tests
t
old
t_{\textrm{old}}
. (While issue-resolution systems such as Agentless have access to the full regression testing suite contained in the original code
c
old
c_{\textrm{old}}
, they do not know which subset of those tests are expected to pass after issue resolution.) The overfitting rate, which means passing now-revealed golden tests
t
gold
t_{\textrm{gold}}
but failing the relevant subset of regression tests
t
old
t_{\textrm{old}}
, is low (13/223=5.8% and 22/194=11.3% with Claude and GPT-4o, respectively). Apart from overfitting, this also shows how well the model performs when golden tests
t
gold
t_{\textrm{gold}}
are exposed. When the model passes the golden reproduction tests, the probability that the issue is resolved is high, but not 100%, because regression tests can still fail. The improvement from using golden tests in issue resolution is modest: the number of resolved instances with the Claude model goes up from 229 to 243, around a 3% increase. This experiment emulates a situation where developers follow test-driven development and write tests prior to generating
c
new
c_{\textrm{new}}
. Unfortunately, the gains are limited, highlighting that current issue resolution systems often miss the bigger picture.
Table 3. Impact of revealing golden test on issue resolution.
Model
# of
Sample
Resolved
Unresolved
%of
Overfitting
Claude-3.7 Sonnet
GPT-4o
5. Discussion
LLMs’ Preference on Focal and Test
Test-based code refinement gives LLMs a choice to modify both the code (focal function) and/or the test. Table 4 shows that for instances where refinement succeeds, the model mostly elects to modify the focal function instead of the test. For each scenario, the number of test updates is very low compared to focal updates. Also, there are few cases where we see the LLMs try to fix both the focal function and the test. That indicates the model has a preference for focal modification and believes that the tests are mostly perfect.
Table 4. LLMs preference for focal/test modifications
Model
Expose
Test
Prompt
Augment
# of Sample
Focal
Update
Test
Update
Both
Update
Claude-3.7 Sonnet
✓
✓
✗
✓
✗
✗
✓(Gold)
✓(Gold)
GPT-4o
✓
✓
✗
✓
✗
✗

✓(Gold)
✓(Gold)

Figure 4. Coverage of the unbiased and overfitted patches.
Coverage for Overfitted Sample
Figure 4 compares the coverage between unbiased code patches (both
t
gen
t_{\textrm{gen}}
and
t
gold
t_{\textrm{gold}}
pass) and overfitted patches for Claude-3.7. The median for unbiased patches is 1, while for overfitted patches it is less than 0.8. Also, the mean coverage is higher for unbiased patches (0.95 vs. 0.9). These results indicate that even though both unbiased and overfitted patches pass observed tests
t
gen
t_{\textrm{gen}}
, overfitted patches have lower coverage.
6. Threats to Validity
Since the benchmarks include only Python repositories, our findings may not generalize to other programming languages. We experimented with two models but did not investigate model contamination or memorization. However, prior works show that model-generated tests are very different from those written by developers. On another note, our approach may be considered a way to measure contamination by exposing overfitted patches. We leave this for future research. Other minor limitations include our reliance on the coverage package for reward formulation. The Python coverage package sometimes does not work due to dependency issues or multithreading. However, this happens in less than 1% of cases, and we assign a coverage of 1 to mitigate the impact of imperfect coverage reports. Our results can also be affected by test flakiness. However, we use pre-built docker containers for the experiments, which should minimize the impact of flakiness.
7. Conclusion
In this work, we systematically show that test overfitting is still a problem in LLM-based program repair. We also show that test-based refinement may resolve some additional issues but increases overfitting. Therefore, using tests for patch generation needs more deliberation. We share the initial and modified code patches at this link: https://zenodo.org/records/17227319