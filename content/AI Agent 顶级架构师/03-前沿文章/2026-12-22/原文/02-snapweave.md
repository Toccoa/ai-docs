# 原文存档｜SnapWeave: Cross-Snapshot Page Sharing for Agent Sandboxes

> 来源：arXiv 2612.30388　｜　日期：2026-12-18
> 原文链接：https://arxiv.org/abs/2612.30388
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Sandboxes provide isolated environments in which AI agents run tools and
interact with applications. With memory snapshots, agents can resume or
branch sandbox execution without rebuilding runtime state.
Snapshots in the same lineage share many disk blocks through
reflink extents, yet Linux’s inode-indexed page cache can cause VMs
restored from distinct snapshot files to cache separate copies of the same
inherited page.
Sharing cached pages across reflinked files has long stalled on mutable-file
hazards such as in-place writes and offset shifts. Our insight is that agent
memory snapshots are immutable and mapped privately (with writes isolated
via copy-on-write). This shifts sharing to page fault routing while keeping
every folio under one canonical source inode.

We present SnapWeave, which routes faults on the same inherited page to a
common file and offset across VMs restored from different snapshots.
An offline index derived from filesystem extents records the source of
each shared range without changing the snapshot format.
By consulting this index at fault time, SnapWeave uses
one private mapping per guest memory region, avoiding the overhead of
thousands of per-range mappings. To support multiple sources per mapping,
SnapWeave bounds readahead to each source range, tracks reverse
mappings per source file for reclaim, and retains source files needed by
active VMs.
Across ten coding, retrieval, browser, and desktop tasks, SnapWeave reduces
the mean execution memory footprint of VMs running concurrently from
three distinct checkpoints by 9.9–30.6% versus standard per-snapshot
mmap restoration.
In sequential restores of a desktop task, it cuts snapshot bytes
read and final snapshot cache occupancy by roughly 40%.
When provisioning 64 VMs concurrently, it adds
at most 4.8% latency over standard restoration and is 2.1×2.1× faster
than an optimized per-range mapping design.

### 1 Introduction

AI agents use sandboxes to run tools, edit files, and interact with browsers
and desktop applications [37, 12, 39].
Unlike stateless serverless computing functions, agent sandboxes retain process state and
intermediate results across tool calls; while waiting for a model response or
user input, a sandbox can be checkpointed and later restored or
forked [15, 29, 46].
Production platforms already rely on this pattern: DeepSeek’s DSec uses stateful
sandboxes for large-scale agent training and
evaluation [25], and Google’s Agent Substrate and E2B snapshot
sandbox memory and filesystem state when sessions
pause [51, 21]. Checkpoints derived from a
common ancestor form a snapshot lineage. Even as branches diverge,
their snapshots can retain many of the same pages from the ancestor.

VMs restored from the same snapshot file can share its clean pages in the
host page cache. Distinct snapshot files in the same lineage can still share unchanged blocks on disk through copy-on-write (CoW)
reflinks on filesystems such as XFS [42, 3]. The files have distinct inodes, however,
and Linux indexes cached file pages by inode and offset. When VMs restored from these snapshots
read the same inherited page, the host can therefore cache it twice
(Figure 1).

Figure 1: VM0VM\_{0} and VM1VM\_{1} restore from snapshots S0S\_{0} and S1S\_{1}, which share the
disk extent containing page pp.
Vanilla caches a separate copy for each snapshot, while SnapWeave maps both VMs
to the same cached page from S0S\_{0}.

The VMs could reuse the cached page if they mapped it from the same file
and offset. One approach maps a shared base file and patches each snapshot’s diff into private memory before execution
so faults do not need to consult a second file, though it materializes pages the VM may never
access [11].
Moreover, sharing is limited to pages
inherited unchanged from the base. If later snapshots inherit the same post-base
modification, each VM restores a private copy.
Another approach maps each contiguous shared or private file interval
(run) separately so VMs can share inherited pages on demand.
A fragmented snapshot can require
thousands of mappings per VM. Even with batching, creating these mappings
adds to restore latency, and the kernel retains mapping metadata for every
run.

This work presents SnapWeave, which backs each guest memory region
with one private mapping spanning multiple snapshot files.
Snapshots are immutable and guest writes affect only private copies, so
inherited ranges retain their contents and offsets across restores.
Before restore, an offline builder identifies ranges backed by the same disk
blocks and selects a canonical source for each: an immutable snapshot
file and offset. It merges adjacent guest ranges that map to consecutive
offsets in the same file and records the resulting runs in a manifest as
overrides to the snapshot’s default mapping.
On a page fault, the kernel consults the manifest
and loads the page from that source or, by default, from the VM’s own snapshot.
Related snapshots in the lineage therefore reuse the same cache entry.
Because the builder identifies shared blocks from filesystem extent metadata,
SnapWeave preserves the flat snapshot format and requires neither guest changes nor online content scans.

Within a multi-source mapping, prefetching, page reclaim, and snapshot
deletion must also respect source routing. First, a fault on a descendant’s
private range could otherwise prefetch neighboring shared ranges under that
descendant’s inode even though demand faults use an ancestor’s copy; SnapWeave therefore clips Linux’s readahead and fault-around to the active source run.
Second, because a single VMA normally registers with only one backing file’s
reverse-mapping tree, host reclaim would miss VMM page-table entries (PTEs)
mapped from other sources; SnapWeave registers source runs per backing file so
file reclaim can locate and unmap shared folios while leaving private CoW
pages under anonymous reverse mapping. Finally, to handle cross-file dependencies safely upon deletion,
a source catalog tracks active backing-file references and updates manifests for future restores.

We implemented SnapWeave on CubeSandbox (Cube), a microVM platform with a
modified Cloud Hypervisor VMM [43].
For each of ten coding, retrieval, browser, and desktop tasks, we concurrently run
VMs restored from three distinct checkpoints.
SnapWeave reduces the time-weighted host memory footprint by 9.9–30.6% relative to standard
per-snapshot restoration (Vanilla).
Across independent branches, host memory savings range from 6.7% to 28.1%. In sequential restores,
cache reuse cuts snapshot bytes read by 20.9% on a coding task and
39.5% on a desktop task.
SnapWeave creates 64 VMs concurrently from one checkpoint in
380 ms (Vanilla takes 362 ms), 2.06×2.06× faster than
batched per-run mappings.

This paper makes three contributions:

1. 
We identify that snapshot immutability and private VM mapping bypass
the mutable-file hazards blocking generic reflink page cache sharing,
enabling cross-snapshot sharing via fault routing without changing
the inode-indexed page cache.

2. 
We design and implement SnapWeave, a cross-snapshot page sharing mechanism for
unmodified reflink snapshots with run-bounded native readahead, per-source reverse mappings for host reclaim, and versioned
live source deletion.

3. 
We model physical page sharing and demonstrate on diverse agent workloads
that SnapWeave substantially lowers host memory use, sequential disk reads, and
step latency under memory pressure while preserving near-Vanilla restore latency.

### 2 Background and Motivation

#### 2.1 Stateful sandboxes and snapshots

An agent sandbox can start from a template (a snapshot of an initialized
microVM) and be checkpointed as the task progresses to pause during model
waits, resume from an earlier point, or fork alternative attempts from an
intermediate state.
Related snapshots can inherit memory state from both the template and later
checkpoints, including loaded runtimes, guest kernel data, and browser or desktop
application state.
Cube and DeepSeek’s DSec use virtio-pmem with direct access (DAX) to share
read-only image data across microVMs [43, 25].
However, memory checkpoints also capture runtime state outside the read-only
image. Restoring related checkpoints can therefore duplicate this state in
memory even when the VMs share a filesystem image.

We call a set of concurrent related restores a frontier. It can contain
replicas of one snapshot as well as distinct snapshots from the same lineage.
The distinction matters: replicas already map one file’s cached pages, whereas
distinct snapshots hold common contents under different file identities.
Sharing inherited pages within a frontier can reduce both host memory use
and repeated disk reads.

#### 2.2 Storage sharing and page cache identity

A snapshot page has a logical location in guest memory, a filesystem block
range, and a page cache key consisting of a source inode and offset. Reflink
lets complete, independently readable files share unchanged
blocks [3]. Writes allocate private storage, but the files retain
separate inodes. Ordinary file-backed restoration consequently uses separate
cache keys even for ranges backed by the same blocks.

The virtual machine monitor (VMM) maps the guest memory snapshot into its address
space. For each mapped range, a virtual memory area (VMA) records the backing
file, offset, and permissions. A private file mapping
loads pages on demand. Reads can map a cached file
page directly, while writes create anonymous CoW pages. Clean pages can be
shared by mappings of the same source key, and cached pages may outlive the
VM that loaded them. Conversely, mappings of separate snapshot inodes
populate distinct host physical frame numbers (PFNs) even when backed by the
same disk blocks: equal stored bytes alone do not yield a shared frame.

Sharing cached pages across reflinked files has stalled in Linux for a
decade [22, 16]. For mutable POSIX files,
sharing one folio across multiple inodes complicates in-place writes, dirty
writeback, and layout-changing operations such as truncation or range collapse,
challenging Linux’s single-owner address space model. Agent memory snapshots avoid
these hazards: snapshots are immutable once saved, never shift offsets, and are
mapped with MAP_PRIVATE so guest writes go to anonymous CoW pages, allowing us
to keep each folio under one canonical inode and share pages by routing page
faults instead of making the page cache multi-owner.

Routing demand faults alone is not enough, because Linux assumes at most one backing file per VMA. Readahead and fault-around touch nearby pages in the active file, risking duplicate caching or wrong mappings across boundaries. Reclaim likewise walks each file’s reverse mapping tree, missing PTEs in unregistered VMAs.

#### 2.3 Alternatives for sharing snapshot state

#### A shared base with a private diff.

Cloud Hypervisor’s delta-snapshot proposal [11] maps a
shared base and eagerly applies the target’s diff to private memory before VM
start, materializing all changed pages. We implement this path in Cube and
compare it with standard demand-mapped restoration (Vanilla) on a coding task
checkpoint whose diff from its template is 314.9 MB. Eager diff takes 2.6×× the restore
latency and 3.1×× the host memory footprint after a brief runtime check
(Table 1). Patching upfront inflates private
memory with untouched CoW pages and loads both the diff file and faulted base
pages into the page cache.

| Metric |
| Vanilla |
| Base + eager diff |
| Restore latency (s) |
| 0.18 |
| 0.47 |
| Memory footprint (MB) |
| 356.2 |
| 1097.6 |
| Guest memory (MB) |
| 81.7 |
| 337.4 |
| Source cache (MB) |
| 226.2 |
| 686.7 |
Table 1: Single-VM restore latency and memory use for a coding task checkpoint.

Even with demand paging, independent diffs against a common base can
duplicate pages that were modified after the base and inherited by multiple
descendants. Parent-relative layers can share these pages, but
must locate each page’s newest definition, by searching layers or building a
flattened index, and retain or replace layers still needed by descendants.

We preserve the platform’s reflink files rather than introduce a
layered memory format. Adjacent agent checkpoints share 43–97% of their
blocks (§6.3.1); reflink shares these unchanged blocks
on disk while keeping each snapshot a self-contained file. Deleting a parent does
not require rewriting its descendants. We use shared extents to identify
inherited ranges, including pages first written after the initial snapshot,
without scanning page contents. If a shared source is deleted, the affected
manifests can be rebuilt without rewriting the remaining snapshot files
(§4.6).

#### User-space demand paging.

A user-space fault handler can also select a shared source page when a VM
faults. Whether the VM can reuse that page depends on how the handler installs it.
Cloud Hypervisor’s built-in userfaultfd restore copies snapshot pages
into guest memory, while its offload daemon copies them into per-VM
memfd objects on demand [1]. Both paths can leave an
extra copy alongside the cached source page.
On our testbed, built-in UFFD without background filling takes 11.3×× as long as
direct file mapping for a cold first pass over 128 MB of guest memory.
Background filling lowers the ratio to 3.5××. SnapWeave maps source
cache pages directly in the kernel’s fault path, avoiding the extra copy
and user-space round trip.

#### One ordinary mapping per source run.

Mapping each canonical source interval (run) with an ordinary file VMA provides
the same source sharing and demand loading. A change in source file or offset
translation requires a separate VMA. Creating many small VMAs adds CPU overhead
during restore, and each VMA consumes about 300 bytes of kernel
memory [24]. Our Multi-VMA baseline installs these mappings
with one batch ioctl and one mmap write-lock acquisition. Batching still
requires VMA allocation,
address-space-tree updates, and file reverse-map registration for every run,
including runs the VM never touches.
§6.4 compares creation time for the two implementations.

We use a fixed logical mapping with an interval index to keep VMM mapping
count independent of source fragmentation. Although the interval index and
reverse registrations still grow with the number of source runs, this avoids
per-run VMA allocation and address-space tree updates at restore time. Because
one VMA’s file and offset can no longer describe every backing source, this
design adds source translation on faults and requires explicit reverse
associations instead of ordinary per-VMA file reverse mapping.

#### 2.4 Requirements and scope

Backing a single guest memory mapping with multiple snapshots in a lineage
imposes three system requirements:

• 
Exact demand routing and write isolation: Faults must resolve
each guest address to the target’s immutable bytes while keeping writes
private via CoW.

• 
Boundary-aware prefetching: Readahead and fault-around must stay
within source runs, keeping sequential prefetch without polluting neighboring
ranges under another inode or mapping wrong-source pages.

• 
Host reclaim and source retention: File reclaim must locate all
VMM PTEs mapping a shared page without disturbing anonymous CoW pages, and
source files remain readable while active mappings exist.

#### Scope.

We target page cache sharing within a trusted snapshot lineage on a single
host; cross-tenant deduplication, cross-host snapshot storage,
external-service rollback, and side-channel defenses are outside scope.

### 3 Modeling Physical Page Sharing

Shared disk extents overstate runtime memory savings because VMs fault in
only part of their memory and overwrite pages via CoW, while aggregate cgroup
totals conflate mapped sharing with unmapped cache.
To separate these effects and formalize what SnapWeave aims to achieve,
we model sharing across a frontier of live VMs.
Snapshot files pack guest memory regions contiguously and omit MMIO holes, so
each file offset is mapped back to a guest physical address (GPA) through the
VMM’s memory region layout. At each GPA, multiple snapshots in the frontier
can resolve to the same immutable source inode and page offset; let cc index
each such (GPA, source page) group.

When multiple mappings resolve to the same source page, we distinguish the
potential memory savings from the savings realized at a given time.
UU measures how many pages could be saved by sharing allocated mappings,
JJ restricts those potential savings to jointly resident mappings,
FF further restricts them to mappings still backed by source files,
and AA measures the physical frames actually saved.

Excluding unallocated holes, let aca\_{c} count allocated snapshot-backed
mappings in the frontier belonging to group cc,
rc​(t)r\_{c}(t) count their present mappings at time tt, and fc​(t)f\_{c}(t) count the
present mappings still backed by source file pages. Let
[x]+=max⁡(x,0)[x]\^{+}=(x,0). We define copy-saving opportunities:

| U U |
| =∑c[ac−1]+,=\_{c}[a\_{c}-1]\^{+}, |
| (1) |
| J⁡(t) J(t) |
| =∑c[rc​(t)−1]+,=\_{c}[r\_{c}(t)-1]\^{+}, |
| (2) |
| F⁡(t) F(t) |
| =∑c[fc​(t)−1]+.=\_{c}[f\_{c}(t)-1]\^{+}. |
| (3) |
These counts capture both within-snapshot sharing (multiple VMs
restored from the same snapshot) and cross-snapshot sharing across distinct
checkpoints.

With Pc​(t)P\_{c}(t) denoting the set of distinct host PFNs for the fc​(t)f\_{c}(t)
file-backed mappings in group cc, the number
of physical frames saved at time tt is

| A⁡(t)=∑c(fc​(t)−|Pc​(t)|).A(t)=\_{c}(f\_{c}(t)-|P\_{c}(t)|). |
| (4) |
Under the stated classification, 0≤A≤F≤J≤U0≤ A≤ F≤ J≤ U.
We report these counts in MB using the 4 KB host page size.
AA counts physical copies avoided relative to giving each such mapping
its own frame: three mappings of one frame save two copies, not one copy per
pair.
The host memory footprint also includes private pages and unmapped cache.

#### Interpreting the breakdown.

At time tt, U−JU-J measures how much potential sharing is lost because
corresponding pages are not resident together. Readahead and mapping policy
can affect which pages are jointly resident.
Within that resident set, J−FJ-F measures the opportunity lost when mappings
no longer refer to file pages. A small gap means most of the opportunity
remains file-backed, regardless of writes elsewhere.
F−AF-A counts file-backed copies that could share but use different frames.

#### Accounting boundaries.

A⁡(t)A(t) counts savings from file-backed pages mapped by multiple VMs at time
tt and excludes unmapped pages in the host page cache.
Cache residency
includes cached snapshot pages whether or not they are currently mapped, such
as readahead fills or pages retained after a VM exits. Cgroup
memory.current charges each page to its owning cgroup
rather than splitting shared pages proportionally across per-VM cgroups, and
includes both private pages and attributed file cache pages.
SnapWeave aims to realize A⁡(t)=F⁡(t)A(t)=F(t) across distinct snapshots without
inflating unmapped source cache residency (evaluated in
§6.3).

### 4 Design

#### 4.1 Overview

Reflink shares unchanged extents across related snapshots on disk.
Exploiting the immutability and private mapping of agent memory snapshots (§2.2),
SnapWeave carries this sharing into memory by routing faults to one canonical source inode per shared range,
leaving Linux’s inode-indexed page cache unchanged.
Offline, a builder identifies shared disk blocks across immutable snapshots and records shared source intervals in a per-snapshot manifest, tracked by a source catalog across snapshot deletions.
At restore time, each guest memory region uses one private mapping whose intervals resolve to their designated immutable file ranges.
In Figure 2,
VM1VM\_{1} (S1S\_{1}) and VM2VM\_{2} (S2S\_{2}) fall back to their own default snapshots for
private ranges (X1X\_{1}, X2X\_{2}) while manifest overrides route shared
range YY to the same file range in S0S\_{0}, reusing the same cached host pages
without copying. Guest addresses and writable state remain private to each VM.
The host uses the runs to route demand faults and bound readahead and
fault-around. During reclaim, the runs also locate PTEs mapping source
folios.

Figure 2: Multi-source restoration. A single private VMA spans multiple
source runs. Manifest lookup selects a source file and offset.
Both VMs map YY at the same logical position to the same range of S0S\_{0};
the private ranges X1X\_{1} and X2X\_{2} come from their respective default
snapshots, S1S\_{1} and S2S\_{2}.

#### 4.2 Extent-derived manifests

An offline builder scans the allocated physical extents of immutable snapshots
on the same filesystem. The builder identifies shared blocks and locates
the corresponding logical range in each snapshot file. One of those files serves as the canonical
source for that range, typically the earliest snapshot. A snapshot’s manifest records where to read
its pages:

• 
Default: the snapshot’s own file and base offset.

• 
Overrides: sparse memory intervals, source IDs, and source offsets.

• 
Source table: source IDs and immutable file references.

An override is emitted only when an allocated extent resolves to a source
other than the target’s default. Adjacent overrides are coalesced when they map to
contiguous offsets in the same source file. These sparse overrides partition
the guest memory region into maximal intervals—called runs—each
backed by a single source (either an override source or the default snapshot
in the gaps between overrides) at a constant source-to-target offset.

The manifest is indexed by interval start and sealed before mapping, and
remains valid only while its source objects are unchanged.
The builder therefore scans immutable snapshots and the source catalog retains
concrete file objects rather than treating extent disk addresses as durable
names. Each published manifest is immutable. Deleting a source snapshot
publishes updated manifests for future restores without altering active mappings
(§4.6).

#### 4.3 Routing faults to shared sources

The VMM maps a logical guest memory region as a single contiguous VMA through
the SnapWeave device, even when adjacent ranges resolve to different snapshot
files. For a fault at host virtual address hh in a VMA starting at bb, the
handler computes region offset o=h−bo=h-b and queries the sealed interval index.
If oo falls within an override starting at ll with source offset ss, the
handler selects that override’s source at byte offset s+(o−l)s+(o-l); otherwise,
it falls back to the default snapshot, bounded by the neighboring overrides.

The kernel module invokes filemap_fault to load the source page through a
temporary source view of the VMA rather than mutating the live VMA during
concurrent vCPU faults. This temporary view points to the VMM’s open file for
the selected source and translated offset, maintaining per-VM readahead state
while sharing the source inode’s page cache. Normal private-fault completion
then installs the returned page at the original logical address, and
subsequent guest writes follow standard private CoW semantics. No content
scanning occurs on the fault path: with ee overrides, index lookup takes
O⁡(log⁡e)O( e) time and source access is direct.

#### 4.4 Preserving source boundaries

Demand faults, prefetching, and neighboring-page installation must agree on
which source owns a logical range. Otherwise, readahead could populate
duplicate cache pages under the wrong inode, or fault-around could map pages
from the wrong source or offset. Both operations therefore respect the bounds
of the containing run (§4.2).

For readahead, our filemap_fault_bounded helper receives
the run’s source-offset bounds. It retains the native mmap readahead predictor and
asynchronous triggers, but clips cache fills and window expansion, reducing
folio order only when needed at a boundary. Fault-around controls page-table
installation rather than cache fills: we translate the mapping window to
source offsets and clip it to the containing run before installing eligible
cached pages, ensuring that only pages belonging to that run enter the VMM’s page tables.

#### 4.5 Reverse lookup for file page reclaim

A single guest memory VMA can map pages from multiple source inodes, so ordinary per-VMA
file reverse mapping cannot find every VMM PTE referencing a source folio.
SnapWeave maintains a reverse interval index for each source file
(Figure 3). VMAs with identical source-run layouts share the same
entries, including those for default-backed ranges. Each entry identifies a
source range and its offset within the guest memory region. When reclaiming a source folio,
the host looks up matching runs, translates the folio’s file offset to a region offset and adds each
member VMA’s base address to locate the candidate PTEs. The host notifies KVM
and unmaps a candidate PTE only if it still maps the source folio. CoW pages remain under anonymous rmap.

This reclaim path
requires a patched host kernel and restricts operations that split,
move, or reprotect a registered VMA, which microVM
memory slots do not require after setup.
Teardown removes the VMA from the layout before its page tables and
storage are freed. The last member’s departure also removes the layout’s
entries from the source indices.

Figure 3: File page reclaim through source-run registrations. Matching runs in
S0S\_{0}’s reverse index lead to each affected layout: one for VMA A (S1S\_{1}) and a
shared layout for VMAs B and C (S2S\_{2}). Reclaim checks the corresponding PTE in
each member VMA: A and B still map PP, so their PTEs are cleared, while C now maps
private CoW page P′P^ and is skipped despite its run registration.

#### 4.6 Source lifetime and snapshot deletion

Separating active mappings from source-file deletion requires coordinating
kernel object lifetimes with manifest updates. Within the kernel, each active
mapping holds file references to its registered sources so an unlinked source
remains readable for later refaults, while per-source mapping locks synchronize
reclaim walks with VMA unregistration before teardown. Across restores, our
source catalog extends this protection to in-flight and future restores.

#### Snapshot deletion and manifest versions.

Reflink snapshots are independently readable files: deleting a parent does
not remove a child’s contents. Canonical mapping nevertheless creates
references to other snapshots’ source files. Our source catalog tracks
these actual manifest dependencies, including default-backed runs, separately
from snapshot history. Marking a snapshot for deletion prevents new manifests
and restore admissions from selecting it and publishes replacement manifest
versions that fall back to each affected snapshot’s own file for those ranges
(losing sharing on those ranges without modifying snapshot files). Because an
admitted restore must acquire its kernel file references before a retiring
source is unlinked, deletion waits for earlier admissions to finish opening
their sources. Existing VMs retain their sealed mappings and file references
untouched, while later restores use the replacement version
(§6.4).

### 5 Implementation

We implemented SnapWeave on Cube in about 4.0K lines of code across an offline
builder and three runtime subsystems (Table 2).
The offline C++ builder queries XFS metadata via FIEMAP [4]
without reading page contents, runs an O⁡(E​log⁡E)O(E E) sweep over EE extents to
construct the canonical map, and coalesces overrides into a reusable manifest
with a flat four-way search tree index.
At runtime, the VMM loads these prebuilt manifests on restore, the kernel
module and host patches handle faults, readahead, and reclaim, and the source
catalog manages manifest versions across source deletions.

| Component |
| Main changes |
| LoC |
| Offline builder |
| Source map and index |
| 593 |
| Cube/VMM |
| Restore integration |
| 792 |
| SnapWeave module |
| Faults and source routing |
| 1670 |
| Host kernel patch |
| Readahead and rmap |
| 534 |
| Source catalog |
| Lifetime coordination |
| 424 |
| Total |
| 4013 |
Table 2: Implementation changes in lines of code, excluding tests and experimental controls.

#### 5.1 VMM integration

Cube’s sandbox service and per-sandbox shim pass the manifest
reference to the VMM; Vanilla restores without a
manifest remain available. The VMM checks the saved
memory layout, opens sources read-only, registers them with
the module’s character device, and imports the default translation and prebuilt index.
The kernel copies and validates the prebuilt index without rebuilding the
interval index during restore.
Each guest memory region is then mapped with MAP_PRIVATE against
that device through the existing VMM registration path, without
guest modifications.

The kernel freezes the configuration before mapping and holds references to registered source files
until the last mapping closes. The VMM can therefore close the configuration descriptor right after setup.
The VMM aborts restoration if manifest parsing, layout validation,
source registration, or mapping fails. Manifests are trusted host configuration
and must reference source files that the restoring process is authorized to open.

#### 5.2 Kernel integration

The module implements fault-around through its .map_pages callback,
which translates and clips the window to the source run before delegating to
filemap_map_pages.
Host patches add source-offset bounds to mmap readahead, run
registration in file rmap walks, and VMA teardown hooks.
SnapWeave stores the reverse index as a Linux interval tree in each source
file’s address_space. Each node points to a
layout whose member list is protected by a reader-writer lock during reclaim
and VMA removal.
The Multi-VMA baseline uses a
batch-mapping interface with the same readahead helper.

#### 5.3 Source catalog

The source catalog implements the lifecycle rules in §4.6
using SQLite WAL transactions [8] and immutable manifest artifacts. Registration
creates a catalog-owned hard link to each snapshot memory file on the same
filesystem, records its object identity, and validates that identity on use.
Deletion marks the source as retiring and rebuilds affected manifests and
binary indices. Overrides referencing that source are replaced with the
target file’s own backing at the corresponding saved-file offsets.
Because those bytes already exist in the target file, no page contents are copied.
Replacement artifacts are written durably before a transaction atomically updates the active manifest versions and dependencies.
A deletion journal makes partial progress resumable.

The catalog’s restore and deletion interfaces coordinate source acquisition
and removal. It tracks each in-flight restore from manifest version
selection through source opening and VMM creation. It unlinks a retiring source’s hard link
only after earlier restores finish. If a create
request’s outcome is uncertain, the record is retained until the server-side
operation is confirmed to have finished, since client death or timeout does
not establish that source acquisition has completed.

### 6 Evaluation

We evaluate SnapWeave by answering three questions:

1. 
How much memory and read I/O does SnapWeave save across related restores,
and how does this translate into performance under tight memory budgets
(§6.2)?

2. 
How much extent overlap yields physical page sharing, and how do shared
sources and run-bounded readahead each contribute (§6.3)?

3. 
How does SnapWeave’s concurrent restore latency compare with Vanilla and
per-run mappings, and what are its offline cost and validation results
(§6.4)?

| Domain |
| Dataset |
| Task |
| ID |
| Coding |
| SWE-bench Verified [27] |
| Django |
| 14011 |
| pytest |
| 5787 |
| scikit-learn |
| 14087 |
| Browser |
| WebArena-Pro [28] |
| MyDrive |
| 151 |
| Penpot |
| 204 |
| Flight Search |
| 340 |
| Retrieval |
| WildClawBench [17] |
| SCP Crawl |
| 01/9 |
| Desktop |
| OSWorld 2.0 [50] |
| FreeCAD |
| 103 |
| Video Masking |
| 053 |
| Impress |
| 004 |
Table 3: Ten tasks across four domains.

#### 6.1 Experimental setup

#### Platform.

All experiments run on an Intel Xeon Platinum 8581C server with 240 logical
CPUs and approximately 488 GB of host memory, running Linux
7.0.14 with our kernel patches.
Each VM has two vCPUs, with 4 GB of memory for Desktop tasks and about 2 GB for all others.

#### Scenarios and workloads.

We select ten long-horizon tasks across four domains, replaying trajectories
recorded with Qwen3.8-27B for Coding and Retrieval, GPT-6 Sol for Browser, and
published Claude Opus 4.7 trajectories for Desktop
(Table 3). In our main experiments, three VMs per task run
concurrently from distinct points along one trajectory and replay their respective
continuations at their recorded intervals, holding guest operations fixed
across restore modes (§6.2.2 evaluates independent
branches and new continuations).

A replay step is a tool call in Coding and Retrieval, a browser action in
Browser, or a recorded agent step in Desktop that may include multiple actions.
In Coding, Browser, and Retrieval, each VM replays ten steps starting
from the initial/template state or two intermediate checkpoints: the first two
model-wait checkpoints (S0S\_{0}, S1S\_{1}) in Coding, saved when the pause after a
tool call while the agent waits for the next model response reaches a
threshold, and those after steps 20 and 40 in Browser and SCP Crawl. MyDrive and
Penpot modify application state, so each VM restores its own backend; in
SCP Crawl (summarizing 50 web pages in OpenClaw), VMs use
recorded model responses and search results while fetching pages live. Desktop
VMs replay twenty steps from three mid-trajectory checkpoints
(S0S\_{0}–S2S\_{2}): steps 120/140/180 in FreeCAD, 60/80/120 in Video Masking, and
60/100/120 in Impress.

Three checkpoints form the smallest frontier spanning multiple progress stages
to capture both base and intermediate sharing. We evaluate higher concurrency
in §6.2.1 and §6.2.4.

#### Baselines and repetitions.

Vanilla uses Cube’s original per-snapshot mapping path. To isolate
mapping-path changes without cross-snapshot sharing, Own-source uses the
same module callbacks as SnapWeave but maps each VM to its own snapshot as a
single default run (§6.3.2 separately evaluates an
Own-source ablation with matching run boundaries).
Each footprint trial starts with a cold host page cache, Linux’s 64 KB default
fault-around window, and the native readahead predictor, which SnapWeave clips to
run boundaries.
Main comparisons of memory footprint and mean step execution time (excluding
recorded waits) run five repetitions per task.
Figures 4 and 7 report means
with min–max error bars.

#### Sharing and memory accounting.

We measure workload memory footprint as the increase in Cube’s parent-cgroup
memory usage above its pre-restore baseline. The parent cgroup captures memory
charged to the sandbox service as well as the per-sandbox cgroups. We report
the time-weighted mean footprint over the execution window and the
end-of-replay footprint. For physical-sharing scans
(§6.3), we stop participating VMMs at the end of replay,
translate packed snapshot offsets through the saved guest memory layout to host
virtual addresses, and inspect only present pages via host pagemap to
avoid inducing faults.

#### Validation criteria.

We check command/exit-code signatures across modes and track infrastructure
exceptions separately. Because our evaluation
measures systems behavior over replayed trajectories, our metrics depend
on faithful execution replay rather than whether the agent resolves the
underlying benchmark task.
We validate data correctness, physical page sharing, and write isolation through
content comparisons, PFN inspection, and CoW tests. Additional checks cover
reclaim/refault and source deletion (§6.4).

#### 6.2 End-to-end savings and performance

#### 6.2.1 Concurrent execution savings

For each task, three VMs resume concurrently from the three trajectory checkpoints in §6.1.

Figure 4: SnapWeave’s reduction in time-weighted mean memory footprint
relative to Vanilla.

Across all ten tasks, SnapWeave reduces the time-weighted host memory footprint
by 9.9–30.6% relative to Vanilla (Figure 4).
Own-source stays within 1.2% of Vanilla on every task, indicating that switching
the mapping path alone has little effect on memory footprint.
Savings are largest in workloads that accumulate rich application or runtime
state: desktop tasks save over 1 GB each, Penpot and SCP Crawl save
1.1 GB and 747 MB, respectively, and MyDrive and Flight Search
save 348 and 436 MB. For coding tasks, the overall reduction is smaller
(9.9–16.5%) because snapshot cache accounts for a smaller share of the
baseline footprint (about half, versus 70% in desktop tasks) and less
of that cache is shared across checkpoints.

Figure 5 shows that these reductions emerge
immediately after restoration in Django, Flight Search, and FreeCAD and
persist throughout execution, with final samples averaging 10.9%, 19.6%,
and 29.3% below Vanilla, respectively.

Figure 5: Execution-time memory footprint for Django, Flight Search, and FreeCAD.

#### Memory savings at higher concurrency.

Figure 6 compares scaling replicas of fixed checkpoints
against scaling distinct checkpoints in FreeCAD. With three fixed checkpoints,
adding replicas leaves absolute savings nearly flat because Vanilla already
shares clean pages among replicas of the same snapshot. By contrast, with one
VM per distinct checkpoint, scaling from 2 to 8 checkpoints, including the
branch root (§6.2.2), increases savings from 584 MB to
4367 MB and raises the relative reduction from 21.5% to 39.4%.

Figure 6: FreeCAD memory savings as the number of concurrent VMs increases.

#### Runtime latency.

Mean step execution time stays close to Vanilla’s across the nine measured tasks,
ranging from 1.8% lower to 2.1% higher
(Figure 7). We exclude SCP Crawl from the timing
comparison because its calls fetch live web pages.

Figure 7: Change in mean step latency relative to Vanilla.

#### 6.2.2 Independent branches and continuations

Figure 8: Branching checkpoint topology.

#### Independent branches.

Whereas §6.2.1 replays segments from one trajectory,
parallel agent exploration also forks independent branches whose actions
diverge. From a common Django checkpoint PP, we fork three independent
attempts (AA–CC), saving checkpoints every 20 tool calls, and fork two
further attempts (DD and EE) from A1A\_{1}, each resuming from its
checkpoint’s conversation history (Figure 8). FreeCAD
follows the same branching topology from S0S\_{0} (step 120) using agent steps recorded with Qwen3.8-27B. We evaluate three concurrent restore
groups—siblings (A1/B1/C1A\_{1}/B\_{1}/C\_{1}), mixed progress (A1/B2/C1A\_{1}/B\_{2}/C\_{1}), and further
branching (D1/E1/B2D\_{1}/E\_{1}/B\_{2})—replaying ten commands per VM in Django and
twenty steps in FreeCAD. Across these groups, SnapWeave reduces the time-weighted
memory footprint relative to Vanilla by 6.7–12.4% (72–123 MB) in Django
and 26.4–28.1% (1140–1160 MB) in FreeCAD
(Figure 9). End-of-replay PFN
scans confirm that jointly resident file-backed mappings share the same host
frames, avoiding 46–58 MB of physical copies in Django at the endpoint.

Figure 9: Memory footprint across Django and FreeCAD branches and continuations.

#### New continuations from different progress points.

When replaying a single trajectory (§6.2.1), an earlier
checkpoint’s continuation executes steps already reflected in a later
checkpoint. To verify that savings hold without this trajectory overlap, we
generate new continuations from A1A\_{1}, A2A\_{2}, and A3A\_{3} (at 20, 40, and 60
tool calls in Django or agent steps in FreeCAD). SnapWeave reduces the
time-weighted memory footprint relative to Vanilla by 14.8% (182.3 MB) in
Django and 31.2% (1251 MB) in FreeCAD (Figure 9).
Across both tasks, checkpoints along one trajectory yield the highest
relative savings, while diverging branches still share substantial inherited
state.

#### 6.2.3 Cache reuse across lifecycles

Routing to common sources also enables page cache reuse when VMs run
sequentially without overlapping in time.
We restore sibling checkpoints A1A\_{1}, B1B\_{1}, and C1C\_{1}
in sequence. Each VM replays ten commands in Django or twenty steps in
FreeCAD and exits before the next VM starts. We drop the host page cache
only before each mode’s three-VM sequence and trace block-layer reads
overlapping snapshot extents.

For the first VM (A1A\_{1}),
Vanilla and SnapWeave perform the same cold reads from shared extents (about
54 MB in Django and 600 MB in FreeCAD). Across B1B\_{1} and C1C\_{1}, however,
Vanilla re-reads those inherited blocks under distinct snapshot inodes,
whereas SnapWeave hits the cached source pages populated by A1A\_{1}—cutting
shared-extent reads by 94.8% in Django (from 109.4 to 5.7 MB) and 98.2% in
FreeCAD (from 1211.9 to 22.0 MB), while private-extent reads remain nearly
unchanged.

Over the full three-VM sequence, this cache reuse reduces total snapshot disk
reads by 20.9% in Django (106 MB saved) and 39.5% in FreeCAD (1.2 GB
saved), and leaves 17.8% and 38.4% less snapshot data in the host page
cache after all three VMs exit.

#### 6.2.4 Performance under tight host memory budgets

Although Linux can reclaim clean snapshot pages, shrinking page cache headroom
under load can still stall execution. We evaluate this effect with 32 closed-loop
desktop VM slots sharing a 16-core parent cgroup (swap disabled) to service a
fixed request queue, replacing each VM upon completion and cleanup.
The queue cycles through 14 checkpoints (replaying 20–80 remaining steps):
the same eight FreeCAD checkpoints (§6.2.1) and the three
checkpoints each of Video Masking and Impress (§6.1). Starting
each run from a cold snapshot cache, we vary the parent-cgroup memory limit
from uncapped down to 20 GB, measuring the high-concurrency window covering
roughly the first 40 completed sessions before the queue drains.
Figure 10 reports mean VM creation time and step
latency for matched replay steps from successful sessions.

Figure 10: VM creation and step latency across host memory budgets at 32 desktop VM slots (∞fty: uncapped).

From uncapped memory down to 24 GB, all measured sessions succeed in both
modes, with median step latencies of 0.31–0.37 s and P95 near 5.2 s, while SnapWeave lowers mean VM creation time across this mixed checkpoint stream
from roughly 0.75 s to 0.30 s by reusing cached source pages across checkpoints. As the budget tightens from 22 to
20 GB, Vanilla’s median step latency rises from 0.43 to 0.74 s and its P95 jumps to
15.18 s. At 20 GB, the parent cgroup accumulates 378 s of memory pressure stall time
under Vanilla versus 154 s under SnapWeave, and four Vanilla sessions fail.
Under the same 20 GB cap, SnapWeave keeps median step latency at 0.39 s and P95
at 5.21 s—matching its uncapped tail latency. At 19 and 18 GB, neither mode
reliably completes the measurement window because of VM creation and cleanup failures.

#### 6.3 Sharing analysis and mechanism ablation

#### 6.3.1 From shared extents to shared pages

Shared XFS extents between adjacent snapshots account for 42.9–97.4% of the
larger snapshot’s allocated footprint in Django, 68.4–69.2% in Penpot, and
71.2% and 81.4% for the two adjacent pairs in SCP Crawl.
Offline analysis of Django checkpoints S0S\_{0}–S2S\_{2} shows that
47.4% of the saving opportunity (UU)
lies outside the template: guest file cache and kernel slab account for about
one third, and free guest pages account for roughly 60%.
In Penpot, 63.7% of UU lies outside the
template, with anonymous LRU pages (nearly all mapped by Chromium) accounting
for 35% and free guest pages for 48%.
Demand paging and guest free page reporting can skip or discard untouched free
pages, but active post-template state must still be preserved across
checkpoints.
Figure 11 shows these layouts in guest-address order; in
FreeCAD, the prominent template-shared band at high guest addresses comes
largely from guest kernel page descriptors for a virtual storage device.

Figure 11: Snapshot extent sharing in guest-address order. Color identifies the
earliest observed snapshot mapping each physical block; within each address
bin, vertical height shows each source’s share of pages.

| Task |
| Allocated UU |
| Joint JJ |
| File FF |
| Actual AA |
| Django |
| 356.7 |
| 49.3 |
| 47.3 |
| 47.3 |
| Penpot |
| 1509.3 |
| 316.7 |
| 286.4 |
| 286.4 |
| SCP Crawl |
| 1615.3 |
| 98.4 |
| 84.2 |
| 84.2 |
| FreeCAD |
| 2980.5 |
| 366.4 |
| 341.9 |
| 341.9 |
Table 4: Potential and realized savings in MB. JJ, FF, and AA are measured at the continuation endpoints. Columns count avoidable physical copies.

Table 4 breaks down potential and realized frame sharing at
the continuation endpoints for the four evaluated frontiers
(§6.1). Under SnapWeave, jointly resident file-backed mappings
of the same source page share one host frame (A=FA=F), and most jointly
resident pages remain clean and file-backed (FF stays close to JJ).
The main gap lies between allocated opportunity and joint residency
(U−JU-J): because each short replay faults in only its active subset of
pages concurrently, endpoint frame savings (A/UA/U) range from 5.2% to
19.0% across the four tasks.

In Table 4, AA counts the physical page copies avoided when
multiple VMs map the same frame at the endpoint.
End-to-end footprint reductions (§6.2.1) exceed these
endpoint frame savings (AA) for two reasons: VMs can also reuse cached pages
accessed at different times during execution, and run boundaries reduce
readahead fills that count toward cgroup memory even when unmapped at the
endpoint.

#### 6.3.2 Effects of run boundaries and shared sources

Both mechanisms enabled by SnapWeave’s extent-derived manifests contribute to the
concurrent savings in §6.2.1.
To separate the effect of run boundaries from cross-snapshot sharing,
Own-source (split) reads from each VM’s own snapshot file while applying the same
run boundaries as SnapWeave for readahead and fault-around.
Across three repetitions, these boundaries reduce time-weighted memory consumption by 45, 632, 577,
and 669 MB in Django, Penpot, SCP Crawl, and FreeCAD, respectively.
Because run boundaries separate ranges with different modification histories,
constraining speculative fills within each run limits prefetching across unrelated neighbors.
Holding these boundaries fixed, routing inherited ranges to shared sources
saves an additional 59, 457, 155, and 559 MB, confirming substantial
gains from cross-snapshot cache sharing itself. Source cache residency
drops by similar amounts in both comparisons.

We also toggle readahead clipping in SnapWeave while keeping source
routing and fault-around fixed. Enabling clipping reduces the time-weighted
footprint by 70 MB in Django and 238 MB in MyDrive. Source cache residency
falls by 65 and 241 MB, respectively. Unlike the single-file boundary
comparison, unclipped readahead under SnapWeave can cross into a shared range
and load it under the descendant’s inode, creating duplicate cache copies
alongside the canonical source in addition to speculative over-prefetching.

Simply disabling readahead to avoid over-prefetching, however, hurts runtime
performance: setting MADV_RANDOM on Vanilla raises mean tool
latency by 19.0% in Django and roughly doubles latency for a recursive
source search in pytest and for importing scikit-learn. By preserving
sequential prefetch within each source run, SnapWeave keeps step execution time
close to Vanilla’s (Figure 7).

#### 6.4 Overheads and validation

#### Concurrent restore latency.

We evaluate concurrent VM creation latency from 1 to 64 VMs on Django checkpoint S2S\_{2} (2 GB memory, 14,377 source runs) and a FreeCAD checkpoint (4 GB memory, 47,642 source runs)
under the setup in §6.1. Vanilla maps its own file. Multi-VMA installs
one file VMA per source run through the optimized batched mapping interface, whereas SnapWeave installs one VMA per guest memory region. Both use the same canonical
sources and bound readahead to each source run. We perform one warmup restore before timing
and report the mean over five rounds.
Figure 12 reports batch creation time from 1 to 64
concurrent VMs. For a single VM, SnapWeave adds less than 8 ms over Vanilla, and
as concurrency scales, its latency closely tracks Vanilla’s—reaching 380
vs. 362 ms (+4.8%+4.8\%) in Django and 1117 vs. 1114 ms (+0.3%+0.3\%) in
FreeCAD at 64 VMs. Multi-VMA, by contrast, is already 1.22×1.22× and
1.55×1.55× slower at 1 VM, and the gap widens sharply beyond 16 VMs to 781
and 2394 ms at 64 VMs (2.06×2.06× and 2.14×2.14× slower than our
approach). Even with batching, Multi-VMA allocates and registers a separate
VMA for every source run in every VM, whereas our single-VMA mapping creates
one VMA per memory region and shares reverse-index entries across VMs with
identical layouts, inserting each source run only once per layout.

Figure 12: Concurrent VM creation time.

#### Offline preparation overhead.

Building manifests and binary indices for nested sets of 4, 6, and 8 FreeCAD
branch checkpoints takes 0.71 s (59,924 redirected runs), 1.12 s (117,059 runs),
and 1.50 s (171,189 runs), respectively—under 0.2 s per checkpoint. All eight
manifests and binary indices occupy 3.28 MB in total, 0.01% of
logical guest memory. Manifests are built offline after snapshots are saved
and reused across restores.

#### Functional correctness.

PFN and content checks validate source translation and private CoW isolation.
Across multiple reclaim rounds with live KVM guests, reclaim properly
invalidates shared-page PTEs, refaults return the expected contents, and guest
writes remain isolated. Host and KVM lifecycle tests also verify
unlink/refault, concurrent admission and deletion, stale-manifest rejection,
and interrupted-admission recovery: deleting a shared source while three KVM
guests remain live preserves active guest memory and private writes while
routing later restores via the updated manifest.

### 7 Discussion

#### When sharing saves memory.

Shared extents establish which pages can share a cache entry, while runtime
savings depend on guest access and host eviction. Both concurrent and
sequential VMs share clean source pages until they are overwritten or
reclaimed. Workloads that modify much of their inherited state still build
large private working sets via CoW, and host reclaim between restores can
evict cached source pages before reuse.

#### Extending beyond reflink filesystems.

Our implementation derives source mappings from shared XFS extents. Systems
such as Firecracker and Cube support incremental memory snapshots [6, 44]
and already identify which pages to save, regardless of whether they use
reflink. An alternative would be to build the manifest at checkpoint time
using that information: unchanged ranges would retain their recorded sources,
and updated ranges would point to the new snapshot. Later branches could thus
share pages first written in an intermediate checkpoint, even without shared
disk blocks.

#### Source retention.

Active VMs retain references to retired source files so they can still fault
in their pages. The host can reclaim those cached pages, but storage occupied
only by the retired file remains allocated until its last reference is
released. During a source replacement, active and newly restored VMs may
also cache the same inherited pages under different inodes, temporarily
reducing sharing.

#### Host integration and per-VM quotas.

Sharing reduces aggregate host memory use, while Linux can charge
a shared page entirely to one cgroup even when several VMs map it. A quota
that limits each VM’s proportional share of physical memory therefore needs
a policy beyond per-VM cgroup limits.
Sharing itself operates within the host’s page cache. Extending it to
cross-host restores would require making the snapshot data available at the
destination and resolving shared ranges against the sources available there.

### 8 Related Work

#### Page sharing across VMs and snapshots.

VMs can inherit pages by forking live state [31].
Other systems identify pages to share using guest hints and virtual-disk
provenance [35] or by scanning memory in the hypervisor [47].
Linux’s KSM merges identical anonymous pages [7] and cannot eliminate
duplicate page cache entries for distinct snapshot files. EROFS’s
inode_share shares page cache entries only across whole identical files,
not shared sub-file ranges of diverging VM
snapshots [2]. At the storage layer,
SnapStore deduplicates chunks [38], and SnapShare
matches full page contents against provider-approved sources and caches
common infrastructure across workers [30].
Among related snapshots in the same trust domain, shared extents establish equality for pages that
were written during a session and inherited by later checkpoints. This
lets SnapWeave identify reusable pages from filesystem metadata and map
them through the host page cache.

#### Sandbox reuse and restoration.

Serverless runtimes can start new instances by forking from warm templates or
checkpoints [36, 19, 14, 48], share
pre-warmed layers or execution environments across
functions [34, 49, 26], or reuse an instance by
resetting its state between invocations [10, 41].
For stateful AI agents, DeltaBox layers filesystem updates and forks from a
frozen template process for millisecond-scale rollback [18], whereas
SnapWeave restores from complete microVM snapshot files without retaining a
live template process.
For microVM snapshots [9], working-set prefetching [45]
and concurrent loading of memory regions [13] reduce startup
latency. These techniques decide which pages to fetch for a restore and
when to fetch them. SnapWeave determines which source file supplies each
range, so a page brought in for one VM can satisfy a later restore from a
different checkpoint. A restore can still prefetch pages that it expects
to touch, subject to the source boundaries.

#### Snapshot formats and mappings.

Cloud Hypervisor’s proposed delta snapshots apply a private diff to a shared base at restore time [11], and its offloaded demand-paging path copies data into memfd [1].
Firecracker supports merging incremental snapshots [6] and demand paging through userfaultfd [5].
Rather than eagerly materializing diffs, copying pages through user space, or merging snapshots, SnapWeave maps inherited ranges directly from the host page cache across branches.

Spice pairs a custom SHELF format with spliceVMA to accelerate
restoring a process snapshot from disk, overlaying sparse snapshot pages onto an underlying file or anonymous memory via an offline interval index [24].
SnapWeave differs in three respects.
First, rather than overlaying one snapshot onto a base file, SnapWeave routes
ranges within one VMA across multiple related snapshots.
Second, SnapWeave preserves unmodified reflink files and derives routing offline from existing extents without a new snapshot format like SHELF.
Third, SnapWeave addresses the demands of multi-source VM memory: per-source reverse mappings for host reclaim, and run-bounded readahead and fault-around to prevent duplicate caching.

#### Compression and deduplication.

Difference Engine exploits sub-page similarity through patching and
compression [23], while Medes deduplicates chunks across
serverless containers [40]. Sabre combines hardware-accelerated
snapshot compression with prefetching [32]. Other systems compress memory
across agent sandboxes [33] or encode checkpoint deltas [20].
These compression and content-deduplication techniques are orthogonal to SnapWeave and could further reduce private or unshared memory.

### 9 Conclusion

Reflink snapshots already capture block lineage on disk, yet mapping each
snapshot separately discards that provenance once pages enter Linux’s
inode-indexed page cache.
Building on the observation that agent memory snapshots are immutable and privately
mapped, SnapWeave carries that lineage into memory without making any folio
multi-owner. With an offline extent-derived index, it routes each inherited
guest range to its canonical source inode at fault time.
Across ten agent workloads, SnapWeave reduces host memory consumption by
9.9–30.6% while keeping concurrent VM creation latency close to standard snapshot restoration. The benefits also extend across restores: a later VM can reuse pages cached by an earlier one, reducing both repeated disk reads and final cache occupancy.
