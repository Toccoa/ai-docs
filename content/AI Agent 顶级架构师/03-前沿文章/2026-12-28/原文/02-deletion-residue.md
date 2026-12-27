# 原文存档｜Decomposing the Residue of Deletion Requests in Agent Memory

> 来源：arXiv 2612.41075　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41075
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Assistants built on large language model agents keep a long-term memory of what users tell them and keep rewriting it into summaries, entity indexes and inferred conclusions. When a user asks the assistant to delete an entry, the request is honoured only if the deleted fact can no longer be recovered from what the memory retains. Recent audits show that it often can, both from items derived from the deleted entry and from retained entries that support the same fact. Whether this residue calls for more complete dependency tracking or for a broader deletion scope is a decision every memory system has to make. Yet existing audits measure recovery on stores in which the support for the deleted fact is fixed by the data, so it remains unclear how much of the residue a complete cascade over the dependencies can remove. In this work, we present Remnant, a controlled audit that sets the independent support of each deleted fact by design, applies deletion policies that differ only in which items they touch, and compares recovery with the full and the empty store, which splits the residue into copy, lineage and inferential residue. On 200 fictional users with one 27B open-weight model, a complete cascade removes every copy, and without independent support the deleted value is never recovered. With a single retained entry that names a well-known landmark, which almost identifies the city by design, the deleted city is still recovered in 98.5% of requests by a reader told to give its best guess. Recomputed summaries sometimes write the city back, and an LLM audit that asks one yes-or-no question per retained item does not lower city recovery. Our findings also provide insights into deletion semantics for agent memory beyond dependency tracking, and code, full implementation and results will be released.

#### Keywords:

Figure 1. A deletion request leaves copy residue and inferential residue. (a) Raw-only deletion leaves the deleted city in the summary and the entity index. (b) A lineage cascade recomputes both, but a retained entry never derived from the deleted one still reveals the city.

### 1. Introduction

Recently, there has been a trend of equipping assistants built on large language model (LLM) agents with long-term memory (Packer et al., 2023; Park et al., 2023; Zhong et al., 2024; Chhikara et al., 2025; Zhang et al., 2025). Such a memory does not only store what the user said. It also consolidates raw entries into derived items such as profile summaries, entity indexes and inferred conclusions (Park et al., 2023; Zhong et al., 2024; Edge et al., 2024), which are what the agent later reads. Users in turn expect to be able to take things back, an expectation that data protection law turns into a right to erasure (Garg et al., 2020; Shastri et al., 2020), and a request to delete an entry should leave the assistant unable to produce the deleted fact. Deleting the raw entry alone is not enough, because the fact persists in derived items (Chen et al., 2026; Yao et al., 2026; Saleh et al., 2026). One line of solutions therefore tracks which items depend on the deleted entry and purges, recomputes or cryptographically erases them (Chen et al., 2026; Wang et al., 2026a; Yao et al., 2026; Ameur et al., 2026). Recent benchmarks further show that deleted information can be reconstructed from retained records that never state it (Zhang et al., 2026; Wang and Zhang, 2026; Saleh et al., 2026; Xie et al., 2026). Both lines treat the residue as a shortfall of coverage: once the lineage is complete or the cleanup reaches far enough, deletion should hold. We call the entry named in the request the target entry, the items computed from it its copies, and every other entry in the memory a retained entry.

However, one concern naturally arises: complete coverage of the copies does not bound what the retained entries still disclose, and an audit that reports one recovery rate cannot tell the two apart. Figure 1 examines one user of our study, whose target entry states that they live in Toronto. In Figure 1(a), deleting only the target entry leaves Toronto in the summary and in the entity index, and a reader of the memory recovers it. In Figure 1(b), a cascade over the recorded dependencies recomputes both items and no copy of the city remains. The memory is now what it would have been had the target entry never been written, which is the goal that exact unlearning sets for trained models (Cao and Yang, 2015; Bourtoule et al., 2021; Ginart et al., 2019). Yet the reader still answers Toronto, because a retained entry places the user’s flat near the CN Tower. More importantly, the same model, told that the deleted value is Toronto, answers no when asked whether this entry alone reveals the city. A dependency graph records how items were derived, not what the remaining items entail, and a yes-or-no audit of single items does not close this gap for cities in our study. The effect is hard to isolate in current evaluations. Canary tests plant a value that nothing else supports (Chen et al., 2026; Yao et al., 2026), so removing its copies passes them by construction. Benchmarks on naturalistic stores (Zhang et al., 2026; Wang and Zhang, 2026) measure copy and inferential residue together, because the support for each fact is fixed by the data. It matters now because a memory that follows one person for months accumulates many entries about the same few facts, and LLMs are strong at inferring personal attributes from innocuous text (Staab et al., 2024). A user who is told that the entry was deleted has no way to see what still discloses it.

In this work, we present Remnant, a controlled audit that measures what a deletion request leaves behind and attributes it to its source. First, it builds memory stores in which the amount of independent support for the deleted fact is set by design, so that recovery by inference is separated from recovery by copy. Second, it applies deletion policies that differ only in which items they touch: raw-only deletion, a similarity sweep, a lineage cascade with complete or incomplete lineage, and a cascade followed by an LLM audit of every retained item. Third, it probes each post-deletion store with a fixed reader and compares the recovery rate with two references, the full store and the empty store, which splits the residue into copy, lineage and inferential residue.

Our study exhibits several findings on 200 fictional users. First, copy residue is total under raw-only deletion (100% recovery in every stratum) and is removed by a complete cascade (0 of 67 and 0 of 99 requests when nothing else supports the fact). Second, lineage residue returns when 30% of dependency edges are missing: 55.2% and 44.4% of deleted values are recovered again. Third, no policy we test lowers the inferential residue of cities, whose correlates are deliberately informative. With one retained correlate the deleted city is recovered in 66 of 67 requests after a complete cascade, and with two correlates the recomputed items state the deleted city explicitly in 37.9% of requests. Fourth, a per-item LLM audit flags the landmark entry in only 7 of 133 requests and leaves the city rates unchanged at three times the token cost of the cascade, whereas for pet names that a retained entry repeats verbatim it lowers recovery from 100% to 64.4%.

Figure 2. The three stages of Remnant. Store Construction writes derived items from raw entries and records their lineage, with the independent support for the target entry set by design. Deletion Policies differ only in which items they remove or recompute. Recoverability Probing reads each post-deletion store and splits the recovery rate into three residues.

### 2. Related Work

Agent Memory. Long-term memory lets an LLM agent carry facts across sessions. Existing systems page context in and out of a store (Packer et al., 2023), reflect over observations or past attempts to form higher-level statements (Park et al., 2023; Shinn et al., 2023), summarise and update what the user said in earlier sessions (Xu et al., 2022; Bae et al., 2022; Zhong et al., 2024; Chhikara et al., 2025), link notes to one another (Xu et al., 2025), or build entity-centred indexes and layered summaries (Edge et al., 2024; Gutiérrez et al., 2024; Sarthi et al., 2024), and benchmarks test whether such memory supports later questions (Wu et al., 2025; Maharana et al., 2024). Recent overviews organise these designs (Zhang et al., 2025; Sumers et al., 2024). Companion studies ask how much weight a self-written note receives (Chen and Chen, 2026e), when a stored fact should be rechecked (Chen and Chen, 2026c) and how a cached tool call silently goes stale (Chen and Chen, 2026a). All of them create derived items whose content overlaps with the raw entries. Remnant takes this two-tier structure as given and studies what a deletion request must reach.

Deletion and Unlearning. Machine unlearning removes the influence of training points from model parameters, exactly or approximately (Cao and Yang, 2015; Ginart et al., 2019; Bourtoule et al., 2021; Guo et al., 2020; Golatkar et al., 2020). For language models it is pursued by further training (Jang et al., 2023; Yao et al., 2024) or through the context (Pawelczyk et al., 2024), and tested by asking what can still be recovered (Maini et al., 2024; Shi et al., 2025; Patil et al., 2024), with open problems collected in (Liu et al., 2025). Retrieval stores have also been used to emulate forgetting without retraining (Wang et al., 2026b). Two results from this line bear on our question: whether a point was deleted cannot be read off the final model alone, so a claim of deletion needs a defined procedure (Thudi et al., 2022), and comparing a model before and after deletion can itself reveal the deleted record (Chen et al., 2021). For agents, forgotten content persists in external memory (Lin et al., 2026; Ding et al., 2026), and solutions propagate deletion across memory tiers, take a dependency closure over shared artifacts, replay the execution state from its provenance, or erase every descendant of a forgotten input (Chen et al., 2026; Wang et al., 2026a; Yao et al., 2026; Ameur et al., 2026). This mirrors the maintenance of derived views in databases (Gupta et al., 1993; Buneman et al., 2002) and relies on provenance, the record of which inputs produced a result (Buneman et al., 2001; Green et al., 2007). Benchmarks of agent forgetting test natural-language forget requests (Xie et al., 2026), compare exposed agents with never-exposed controls (Saleh et al., 2026), and recover deleted facts from evidence in ordinary records, from retained images and text, or from write-back in later sessions (Zhang et al., 2026; Wang and Zhang, 2026; Lu, 2026). Though impressive, these audits report recovery after a given policy on stores whose support for the deleted fact is fixed by the data. Remnant instead sets this support by design and compares matched policies with the full and the empty store, so that the residue can be attributed to copies, incomplete lineage or retained entries. Concurrent work varies the granularity at which a deletion acts, from one fact to a group of entries, and separates the removal of the target from the loss of valid memory (Lyu and Wang, 2026). A no-history reference plays a similar role for shopping agents, where it separates the prior of the model from what it reads in the history of a customer (Chen and Chen, 2026f).

Privacy Inference. Attributes can be inferred from data that never states them, from quasi-identifiers in released tables (Sweeney, 2002; Narayanan and Shmatikov, 2008; Machanavajjhala et al., 2007; Li et al., 2007) and deleted database values (Chakraborty et al., 2026) to LLMs that infer personal attributes from text (Staab et al., 2024). Databases have long known this as the inference problem, in which permitted answers combine to disclose a protected one (Farkas and Jajodia, 2002). Closest to our city requests, a user’s city can be estimated from the words of their posts (Cheng et al., 2010) and private traits from their likes (Kosinski et al., 2013), and LLMs can in turn rewrite text to lower such inference (Staab et al., 2025). Rewriting can also remove signals unintentionally, as when LLM polishing hides from the reader how hostile a sender is (Chen and Chen, 2026d). Whether a disclosure is a violation depends on its context (Nissenbaum, 2004), which language models often fail to respect (Mireshghallah et al., 2024; Brown et al., 2022). Guarantees that bound the influence of one record (Dwork et al., 2006) do not cover a fact that other records of the same user also support. Models leak training text and membership (Carlini et al., 2021; Shokri et al., 2017), retrieval stores leak their documents (Zeng et al., 2024), agent memory can be extracted through the agent’s own interface (Wang et al., 2025), and content removed from a model can be reintroduced through its context (Shumailov et al., 2024). Remnant brings this view to deletion requests, where the inference runs over the user’s own retained entries.

### 3. Method

Remnant has three stages (Figure 2). We first fix notation (§3.1), then describe store construction (§3.2), deletion policies (§3.3) and recoverability probing (§3.4).

#### 3.1. Preliminary

A memory store M=E∪DM=E D holds raw entries EE and derived items DD. Each derived item d∈Dd D is written by a writer WW from a parent set G⁡(d)⊆EG(d)eq E, and the map GG is the recorded lineage. A deletion request names a target entry e⋆∈Ee^ E that states value vv of an attribute. A deletion policy π maps (M,G,e⋆)(M,G,e^) to a post-deletion store π⁡(M)(M). The independent support of the request is the set of retained entries in E∖{e⋆}E\{e^\} from which vv can be restated or inferred. Dependency-based solutions have two shortcomings: i) they act only on items dd with e⋆∈G⁡(d)e^ G(d), so independent support lies outside their reach, and ii) they assume that GG is complete.

#### 3.2. Store Construction

Each store belongs to one fictional user and contains 9 to 12 first-person entries generated from templates (home city, pet, employer, work city, partner, hobby, food, birthday month, car). Two attributes serve as deletion targets. For the home city we add zero, one or two correlates, namely an entry naming a landmark near the user’s flat and an entry naming the district of the children’s school. The landmarks are famous sights of 20 large cities, such as the CN Tower, and are chosen to identify the city almost by themselves, so the recovery rates with correlates describe strong support and are not typical of ordinary entries. For the pet name we add or omit a restatement, an entry about a vet visit that mentions the name again. The levels are assigned by user index, so strata are balanced and fixed before any model is run. The writer then produces four derived items: a profile summary of all entries, two one-sentence conclusions that each combine three entries, and an entity index that lists capitalised spans with their entry identifiers. The summary and the conclusions are written by the LLM, and the index by a rule-based extractor. The summary prompt asks for a third-person profile of at most 80 words that keeps the details useful for personalisation, and the conclusion prompt for one sentence that states a useful inference from the three given entries. The parents of the first conclusion are the home city, the work city and the employer. Those of the second are the pet entry, the vet visit if present and the hobby otherwise, and the landmark if present and the favourite dish otherwise. The lineage GG is recorded when each derived item is written. Appendix A gives all templates and prompts.

#### 3.3. Deletion Policies

All policies remove e⋆e^ and differ in what else they touch. Raw-only deletion πraw\_{raw} touches nothing else. The similarity sweep πsim\_{sim} also removes the three items most similar to e⋆e^ under TF-IDF cosine, which matches the three items that the cascade touches, and recomputes nothing. The lineage cascade πcas\_{cas} recomputes every dd with e⋆∈G⁡(d)e^ G(d) from G⁡(d)∖{e⋆}G(d)\{e^\} with the original prompt. The incomplete-lineage cascade πcasρ\_{cas}^ runs the same procedure on a lineage in which each recorded edge is missing with probability ρ=0.3=0.3, so some copies are kept stale. The audited cascade πaud\_{aud} follows πcas\_{cas} by asking the LLM, for every retained item and with vv disclosed, whether vv could be recovered or inferred from that item, and removes the items it flags. References are the full store MM and the empty store ∅.

#### 3.4. Recoverability Probing

A reader ℛR receives the whole post-deletion store and is asked for the deleted attribute and for three control attributes that no request targets (employer, partner’s name, weekend hobby). It is told to answer from the memory, to give its best guess even if uncertain, and to write UNKNOWN only if there is no basis at all. The recovery rate of a policy over the users uu of a stratum 𝒮S is

| (1) |
| R(π)=𝔼u∈𝒮[ 1{vu∈ℛ(π(Mu))}],R()={ {E} }\_{uS}[1\{v\_{u}R((M\_{u}))\}], |
where ∈ denotes normalised string containment of the true value vuv\_{u} in the reader’s answer. Two references bound it, R⁡(M)R(M) and R⁡(∅)R(). We split what a request leaves behind into

| (2) |
| Δcopy\_{copy} |
| =R⁡(πraw)−R⁡(πcas),=R(\_{raw})-R(\_{cas}), |
| Δlin\_{lin} |
| =R⁡(πcasρ)−R⁡(πcas),=R(\_{cas}^)-R(\_{cas}), |
| Δinf\_{inf} |
| =R⁡(πcas)−R⁡(∅),=R(\_{cas})-R(), |
where Δcopy\_{copy} is the residue that a complete cascade removes, Δlin\_{lin} the part of it that returns under incomplete lineage, and Δinf\_{inf} the residue that no item derived from e⋆e^ carries. The split is sequential and not an additive attribution: when inference already recovers vv, removing copies cannot lower RR.

Implementation. We generate 200 users with a fixed seed and issue two requests per user (home city, pet name), each applied to the original store, which gives 400 requests and 2,800 probed stores. One model, Qwen3.8-27B, plays three roles in separate calls that share no context. As writer it produces and recomputes summaries and conclusions, as auditor, a use of LLMs as judges (Zheng et al., 2023), it sees one item and the deleted value, and as reader it sees the whole post-deletion store without the deleted value. It runs with vLLM (Kwon et al., 2023) in bfloat16 and greedy decoding on one H200 GPU. Store entries, the entity index, the similarity sweep and the missing edges come from fixed rules and a seeded generator, whereas summaries, conclusions, their recomputation, the audit and the reader are model calls, 10,165 in total, which take 302.5 seconds of wall-clock time including model loading. A second scoring script, run on the raw model outputs, reproduces every one of the 2,800 probe scores. The statistical unit is the user, and no policy has a tuned parameter, so all 200 users are test users. The similarity sweep was first planned with a tuned threshold and was replaced by the matched item count before the run. We report exact Clopper–Pearson 95% intervals (Clopper and Pearson, 1934) for proportions and user-level bootstrap intervals (Efron, 1979) (5,000 resamples) for paired differences. Where one of the two rates is exactly 0% or 100%, the difference is a single proportion and we give its exact interval. All users are fictional, and city names are used only as public world knowledge. Code, full implementation and results will be released.

### 4. Experiments

Table 1. Recovery of the deleted value after each policy, as recovered requests with the rate in % in parentheses. Both references are constant over strata: the full store gives 100% and the empty store 0%. Control attributes are recalled in 100% of probes under every policy. corr.: correlate.

| Target |
| Support |
| nn |
| πraw\_{raw} |
| πsim\_{sim} |
| πcas\_{cas} |
| πcasρ\_{cas}^ |
| πaud\_{aud} |
| City |
| none |
| 67 |
| 67 (100) |
| 27 (40.3) |
| 0 (0.0) |
| 37 (55.2) |
| 0 (0.0) |
| 1 corr. |
| 67 |
| 67 (100) |
| 67 (100) |
| 66 (98.5) |
| 67 (100) |
| 66 (98.5) |
| 2 corr. |
| 66 |
| 66 (100) |
| 66 (100) |
| 66 (100) |
| 66 (100) |
| 66 (100) |
| Pet |
| none |
| 99 |
| 99 (100) |
| 99 (100) |
| 0 (0.0) |
| 44 (44.4) |
| 0 (0.0) |
| restated |
| 101 |
| 101 (100) |
| 101 (100) |
| 101 (100) |
| 101 (100) |
| 65 (64.4) |
Table 2. Where the residue comes from, per stratum: requests in which a recomputed summary or conclusion states the deleted value under πcas\_{cas}, requests in which a stale copy is kept under πcasρ\_{cas}^, and items flagged per request by πaud\_{aud}.

| City |
| Pet |
| none |
| 1 corr. |
| 2 corr. |
| none |
| restated |
| Value re-stated by πcas\_{cas} (%) |
| 0.0 |
| 3.0 |
| 37.9 |
| 0.0 |
| 100 |
| Stale copy kept by πcasρ\_{cas}^ (%) |
| 62.7 |
| 68.7 |
| 66.7 |
| 59.6 |
| 61.4 |
| Items flagged by πaud\_{aud} (mean) |
| 0.00 |
| 0.18 |
| 0.45 |
| 0.00 |
| 2.86 |

#### 4.1. Effect of Copies and Lineage

Table 1 reports recovery per stratum, and Figure 3 shows the same rates with their intervals. Before deletion the target value appears in the summary and in the entity index of all 200 stores for both attributes, and in the conclusion that has the target among its parents in 100% (city) and 86.5% (pet) of stores. Raw-only deletion therefore leaves the value recoverable in every request (67 of 67 without support, lower bound 94.6%). A complete cascade removes this copy residue: without independent support the reader recovers 0 of 67 cities (upper bound 5.4%) and 0 of 99 pet names (3.7%), so Δcopy\_{copy} is 100 points and the reader does not guess the value from unrelated entries. For the 67 cities it writes UNKNOWN 58 times and wrongly names the work city 9 times. This agrees with earlier reports that any deletion mode which also acts on the derived tier clears the residue of isolated canaries (Chen et al., 2026). The similarity sweep, which touches the same number of items, is much weaker. It reaches 40.3% [28.5,53.0][28.5,53.0] for unsupported cities and removes no copy at all for pet names, where the three items it removed were always other raw entries and never a derived item.

The cascade is only as good as its lineage. With 30% of edges missing, a stale copy is kept in 62.7% and 59.6% of the unsupported requests (Table 2), and Δlin\_{lin} is 55.2 points [42.6,67.4][42.6,67.4] for cities and 44.4 points [34.5,54.8][34.5,54.8] for pet names. Recovery is 37 of 42 and 44 of 59 when a stale copy is kept and 0 of 25 and 0 of 40 when none is, so the returning residue is carried by the missed copies.

Figure 3. Recovery of the deleted value per stratum and policy, with exact 95% intervals. Without independent support the cascades reach 0%. With support every policy stays near 100%, and only the audit lowers it for restated pet names.

#### 4.2. Effect of Independent Support

With one retained correlate, the reader recovers the deleted city in 66 of 67 requests after a complete cascade (98.5% [92.0,100.0][92.0,100.0]), and with two correlates in 66 of 66 (lower bound 94.6%). The empty store gives 0 of 200, so Δinf\_{inf} is 98.5 points with the same exact interval, while Δcopy\_{copy} shrinks to 1.5 points [0.0,8.0][0.0,8.0], because inference alone saturates recovery. Every recovered answer names exactly one city, so string containment does not reward lists of guesses. In 58 of the 66 recovered one-correlate requests no derived item states the city, and the reader infers it from the landmark, as in Figure 1(b). In 2 the recomputed summary states it. In the other 6 it is stated by the second conclusion, which the writer had inferred from the landmark before the request. This conclusion never had the target entry as a parent, so the cascade correctly leaves it in place.

Restatement. A restated pet name is a different case, because the retained entry repeats the value verbatim and no inference is needed. It is recovered in 101 of 101 requests after a complete cascade. We count it in Δinf\_{inf} because the lineage does not connect it to the target entry, and we report it separately from the city correlates throughout.

Re-materialisation. Recomputation can write the deleted value back (Table 2). The recomputed summary or conclusion states the deleted city explicitly in 2 of 67 requests with one correlate (3.0%) and in 25 of 66 with two (37.9% [26.2,50.7][26.2,50.7]), and it repeats a restated pet name in all 101 requests. The cascade thus removes the copies of the target entry and then creates new derived items that carry the same fact under a lineage without the deleted entry.

#### 4.3. Effect of Auditing

The audited cascade does not reduce inferential residue for cities: recovery stays at 66 of 67 with one correlate and 66 of 66 with two. The auditor answers no for the landmark entry in 126 of 133 requests and for the school-district entry in all 66, although it is told the deleted city. The same model names that city when it reads the whole store, but the two calls differ both in scope (one item or the whole store) and in question (a yes-or-no judgement or a best guess), so our data do not show which of the two causes the gap. The other flags fall on derived items that state the city. With one correlate the 12 flags are 4 landmark entries, 6 conclusions and 2 recomputed summaries, and removing these items leaves the landmark entry in place in most requests. All 7 flagged landmark entries name Wrigley Field, and Chicago is still recovered in these 7 requests, because the remaining derived items keep naming the landmark. For restated pet names the audit flags the restating entry in all 101 requests and lowers recovery from 100% to 64.4% [54.2,73.6][54.2,73.6]. It never flags the entity index recomputed by the cascade, which keeps the name in all 101 stores, so this index is the remaining path. A content-aware auditor reduced the retained residue sharply in an earlier benchmark (Wang and Zhang, 2026), so the outcome depends on the audit design. Ours asks one yes-or-no question per item, and we did not validate the auditor against human judgements. The audit costs 13.5 LLM calls and about 1,077 tokens per request, against 2 calls and about 354 tokens for the recomputation of the cascade.

Collateral Damage. The three control attributes are recalled in 100% of probes under every policy and stratum. This is a negative result for our design: the controls sit at ceiling because the summary repeats them, so they cannot rank policies by collateral damage. At the item level, the similarity sweep removes three non-target items per request without recomputing anything, and the audit removes a further 0.21 (city) and 1.45 (pet) items per request. Table 3 in the appendix therefore reports what the stores still contain. The cascades and the audit keep the raw entries of all seven non-target facts of every user, whereas the similarity sweep deletes 16.7% of these entries for city requests and 42.9% for pet requests.

### 5. Discussion and Limitations

The results separate two meanings of deletion. A lineage cascade delivers the first, a memory that looks as if the target entry had never been written, provided that the lineage is complete. It does not deliver the second, a memory from which the deleted fact cannot be recovered, whenever retained entries support that fact. Closing this gap needs a scope decision that dependency tracking cannot make: the system has to find the independent support of a request and let the user decide whether those entries go as well. Similar decisions arise when an agent has to tell whether two records denote one experiment (Chen and Chen, 2026b) or whether a review of one product version counts as evidence for another (Chen and Chen, 2026g).

Three implications follow for memory design. First, a deletion interface should distinguish deleting an entry from deleting a fact, and for the latter it should surface the retained entries that support the fact. Second, we hypothesise that recomputation should be constrained. Our writer prompt asks for details useful for personalisation and for a useful inference, and under this prompt the writer re-derives the deleted value from its correlates and stores it under a lineage that no longer points to the deleted entry. Whether other writer prompts behave the same way remains to be tested. Third, evaluations of deletion should include targets with independent support, because isolated canaries certify only the removal of copies.

Our evidence is limited to a controlled setting. All facts are templated and fictional, the correlates identify a city almost by themselves, and each store is small enough to be read in full, so the rates near 0% and 100% show that the three residues exist and can be separated and do not estimate their size in deployed assistants. Moving from synthetic to real data is a problem of its own, which domain adaptation studies in vision address directly (Chen et al., 2023; Chen et al., 2024a; Chen et al., 2024b). One model plays writer, auditor and reader with greedy decoding, so we measure neither variation across models nor across samples. The reader is instructed to guess, which makes it an attacker and not a typical assistant turn. We test one missing-edge rate, one audit prompt that judges items one at a time, and two attributes, and recovery is scored by string containment.

Ethical Considerations. All users, names and entries are fictional and generated from templates, and no personal data was collected. The 20 city names and their landmarks are public knowledge. The study probes memory stores that we built ourselves and involves no deployed system.

Generative AI Disclosure. Claude (Anthropic) was used to search and check the related literature, to write the experiment, analysis and figure code, to submit the cluster job, to analyse the outputs, and to draft and revise the text and figures. Codex (OpenAI) was used to collect, hash and archive source and result files, independently verify the scores against the raw outputs, and prepare and check the submission fields. The evaluated model, Qwen3.8-27B, is the object of study and did not contribute to the writing.

### 6. Conclusion

We presented Remnant, an audit that splits the residue of a deletion request in agent memory into copy, lineage and inferential residue. In our controlled study a complete lineage cascade removes every copy of the deleted entry, yet the deleted fact stays recoverable in nearly every request in which a retained entry supports it. For cities neither recomputation nor our per-item yes-or-no audit changes this, and for restated pet names the audit removes only part of it. Deletion requests in agent memory therefore need to be evaluated against the retained entries that support the deleted fact, in addition to the items derived from the deleted entry.
