# 原文存档｜Verifying Distributed Systems with Self-Checking Workloads

> 来源：arXiv 2612.15270　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15270
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Formal verification can establish the correctness of a distributed system across
all executions, including concurrency, crashes, and network failures. While
modern LLMs can write formal proofs with little human effort, formulating the
right top-level theorems for complex systems remains challenging. We propose
formulating correctness theorems for distributed systems using self-checking
workloads (SCWs): executable programs that drive a system with client
operations and assert end-to-end correctness properties, such as
linearizability, on the results. Unlike traditional formal specifications, SCWs
are as easy to write and understand as end-to-end tests, yet proving that an SCW
never fails guarantees correctness across all concurrent interleavings,
crashes, and network failures.

Holt is our framework for using AI agents to automatically construct
machine-checked proofs of SCW safety for Go distributed systems.
Using Holt, we verified correctness properties for nine
open-source production and research systems, including linearizability of
etcd’s production Raft library.
Proving these theorems required several code changes to the systems, some of
which have since been adopted by their developers.

### 1 Introduction

Formal verification is on the cusp of being practical for real-world distributed
systems. Distributed systems have long been a target of formal verification research,
because concurrency, crashes, and network failures give rise to an enormous number
of possible executions, making it easy for developers to overlook a tricky ordering
of events that leads to incorrect behavior.
Formal verification is attractive because it can prove that a system is correct across
all executions. But scaling verification to large codebases requires large
proofs, which have traditionally taken too much human effort to be practical.
Now, however, LLMs are capable of writing proofs autonomously, thus removing a
long-standing barrier to applying verification to real systems.

With LLMs reducing the cost of writing proofs, a key remaining challenge lies in
coming up with theorems to prove for a system. Prior verified distributed
systems prove theorems expressed in mathematical formalisms that are unfamiliar
to most developers, such as concurrent separation
logic [81, 53, 16] or TLA+TLA^{+} [54]. While LLMs
can assist in writing these theorem statements, auditing them after the fact
remains difficult, and there is a risk that the LLM has proven a theorem that
misses properties that a developer cares about.

To address this, recent work has suggested extracting theorem statements from a
codebase’s existing tests. For example, Anthropic and
Theorem [61] recently took a large corpus of
fuzz tests from the OSS-Fuzz project and proved that the tested systems would
never crash and that no assert statements would be violated, for any possible
inputs that the fuzzer could generate. This kind of theorem is simple to
understand and is expressed in terms that are familiar to developers. However,
a limitation of this approach is that existing fuzz tests may exercise only a
small part of a system, and the properties checked by asserts are typically
simple, leaving out important aspects of correctness.

This paper argues that it is possible to scale up this approach to verify full
functional correctness of distributed systems by asking developers to write a
form of test that we call self-checking workloads (SCWs). An SCW is
written as a set of programs that run across multiple machines, execute a
workload that nondeterministically exercises a wide range of a system’s
behaviors, and assert correctness properties about the resulting execution (the
“self-checking” part). For example, an SCW for the etcd key-value store
might start the etcd server implementation on a set of server machines, run
several client machines that issue random put and get
operations, and use an orchestrator machine to collect the history of operations
from all clients and assert that this history is linearizable using a checker
such as Porcupine [2].

Once a developer has written an SCW, our new framework Holt allows them to
prove that the SCW programs running on the machines never panic, for every possible
cluster configuration, thread interleaving,
choice of operations in the workload, and pattern of network partitions and
machine crashes. SCW theorems are therefore powerful because they prove the
system’s correctness for every possible execution.
At the same time, SCWs are easy to formulate and understand because they are written as executable code
rather than sophisticated logical formulas.
In fact, SCWs are often simpler to write than good integration tests because they do not require writing harnesses or test code
that drives the system into specific concurrency configurations, network setups, or failure modes that are more likely to elicit bugs.
Finally, SCWs can
capture properties that span the execution of the whole workload, such as
linearizability across requests, crash durability, or access control checks
(e.g., once permission is revoked, future requests should be denied).

Holt is a framework for stating and proving SCW theorems about systems written
in Go, and provides support for AI agents to write proofs, relying on the Lean
proof assistant [22] to ensure that proofs are correct without
requiring the developer to explicitly read or audit them. Holt builds on the
Grove framework [81] for proving distributed systems using
concurrent separation logic (CSL). To help AI agents write proofs on top of
Grove, Holt provides a set of natural language hints about how agents should
construct CSL specs, invariants, and proofs for individual functions.

Using Holt, we verified large parts of etcd (∼32k lines of code proven
with ∼1M lines of proof and 138 axioms), culminating in theorems capturing
the correctness of the Raft library used by etcd, the etcd key-value
API, and the abstraction layer on top of etcd used by Kubernetes. In
addition to etcd, we applied Holt to the HashiCorp Raft
library and seven research prototypes based on prior systems papers.
For each, we wrote SCWs to check linearizability and proved that the SCWs never fail, with
almost no developer involvement in the agent proof process. The agents had to
fix several bugs in these systems, including etcd, to prove the
theorems.

The contributions of this paper are:

• 
An approach to formulating correctness theorems for distributed systems
with self-checking workloads: SCW theorems state that an end-to-end assertion
about the whole cluster’s execution never fails, capturing sophisticated
functional correctness properties such as linearizability, crash durability,
watch ordering, and access control.

• 
Holt, a framework for using AI agents to prove self-checking workloads
for distributed systems in Go.

• 
A case study of applying Holt to etcd, HashiCorp Raft, and a variety of
research prototypes of distributed systems, including an analysis of the
code changes (e.g., bug fixes) that the agents made to prove the
theorems, the performance impacts of these changes, and the effort
required to re-prove a system after a change.

All of Holt is publicly available including the verified etcd
SCWs.
11
 1
 
 
 
 The generic framework at the time of writing is at
https://github.com/mit-pdos/perennial/tree/8386854bd9ee3a1b47b29c38dc12f0ce2d0ca55f.
The case studies and AI skills are at
https://github.com/mit-pdos/etcd-grove/tree/aef24f7ff976f340f0fbbc4686076a01edfabbad.
Using this public release, an independent research group applied Holt to their
protocol and shared their experience (see §5).

Holt’s approach has several limitations. SCW theorems cover only safety
properties, not liveness. They also guarantee correctness only for the
operations, configurations, and properties exercised by the workload.
Finally, the guarantees are subject to the correctness of Holt’s trusted
assumptions, including trusted semantics and specifications for unverified code
like the Go runtime, gRPC, and the network (§3.2).

### 2 The SCW approach

Our approach to verifying distributed systems is to write self-checking
workloads (SCWs) and prove that they never fail. SCWs are programs that run the
distributed system, invoke operations against it, record responses, and check
system-level properties, such as linearizability, on the recorded trace. Holt enables developers to state a theorem that guarantees that all executions of the
SCW have no top-level failures (no panic in Go), covering the entire
distributed system (including concurrency, networking, and tolerated crashes).
Because the theorem quantifies over every choice the SCW and its environment can
make (the operations that clients issue, when they issue them, the scheduling of
threads, and the messages that the network loses, reorders, or retransmits), it
rules out bugs anywhere in the system implementation that such an execution
could expose.

1  
type Node interface {
  2  
Propose(ctx context.Context, data []byte) error
  3  
ProposeConfChange(ctx context.Context,
  4  
cc pb.ConfChangeI) error
  5  
ReadIndex(ctx context.Context, rctx []byte) error
  6  
Step(ctx context.Context, m *pb.Message) error
  7  
Tick()
  8  
Ready() <-chan Ready // next batch for the application
  9  
Advance() // application is done with the batch
  10  
ApplyConfChange(cc pb.ConfChangeI) *pb.ConfState
  11  
// … Campaign, TransferLeadership, Status, Stop, etc.
  12  
}
  13    14  
type Ready struct {
  15  
*SoftState
  16  
*pb.HardState
  17  
ReadStates []ReadState
  18  
Entries []*pb.Entry // append to storage, then
  19  
Messages []*pb.Message // send, and
  20  
CommittedEntries []*pb.Entry // apply
  21  
Snapshot *pb.Snapshot // install, if non-nil
  22  
MustSync bool
  23  
}
  24    25  
// Raft reads its log through Storage.
  26  
type Storage interface {
  27  
InitialState() (*pb.HardState, *pb.ConfState, error)
  28  
Entries(lo, hi, maxSize uint64) ([]*pb.Entry, error)
  29  
Term(i uint64) (uint64, error)
  30  
LastIndex() (uint64, error)
  31  
FirstIndex() (uint64, error)
  32  
Snapshot() (*pb.Snapshot, error)
  33  
}
  34    35  
// The application writes it, e.g., through MemoryStorage.
  36  
func (ms *MemoryStorage) Append(ents []*pb.Entry) error
  37  
func (ms *MemoryStorage) ApplySnapshot(s *pb.Snapshot) error
  38  
func (ms *MemoryStorage) CreateSnapshot(i uint64,
  39  
cs *pb.ConfState, data []byte) (*pb.Snapshot, error)
  40  
func (ms *MemoryStorage) Compact(i uint64) error

Figure 1: Raft’s API (simplified). The application drives Node and
implements Storage, which Raft reads; the application writes the log
through its own methods, here MemoryStorage’s.

#### 2.1 Example SCW for Raft library

SCWs enable developers to state correctness properties for complex
concurrent interfaces. For example, consider the interface of the Raft
library in etcd, as shown in Figure 1. The API of
the Raft library is complex, because it leaves storage, networking,
and applying entries to the application, and expects the application to run a loop over Ready batches.
Each batch holds new entries to persist, messages to send, committed
entries, and possibly a snapshot. The application must persist the
entries before sending the messages, apply the committed entries, and
then call Advance. Meanwhile Raft keeps reading the same storage,
and the application may snapshot and compact the log at any time, as
long as it never discards an entry Raft still needs.

1  
// Runs as a background thread on each server machine
  2  
func (r *Replica) run(…) {
  3  
var pending []raft.ReadState
  4  
lead := false
  5  
for {
  6  
var rd raft.Ready
  7  
select {
  8  
case rd = <-r.node.Ready():
  9  
case <-r.stopc:
  10  
r.runDone <- struct
  11  
return
  12  
}
  13  
…
  14  
r.storage.Append(rd.Entries)
  15    16  
for _, b := range r.storage.saveReady(…) {
  17  
durable.Write(r.file, string(b))
  18  
}
  19  
… // send messages, handle snapshots, etc.
  20  
}
  21  
}
  22    23  
// Runs on each server machine (may crash and restart).
  24  
func RunReplica(d Deployment, i uint64) {
  25  
if !WellFormed(d) || i >= uint64(len(d.Replicas)) {
  26  
return
  27  
}
  28  
kvraft.RunNode(i+1, kvraft.JoinAddrs(d.Replicas), d.Dir, d.Voters, …)
  29  
}
  30    31  
// Runs on the client machine (never crashes).
  32  
func Check(d Deployment) {
  33  
if !WellFormed(d) {
  34  
return
  35  
}
  36  
go func() {
  37  
for {
  38  
go reconfigure(randomConfiguration(d))
  39  
}
  40  
}()
  41  
put(d, "x", "1")
  42  
if get(d, "x") != "1" {
  43  
panic("a Get did not return the value of the Put before it")
  44  
}
  45  
}

Figure 2: An SCW for etcd’s Raft library (simplified). RunReplica runs on
each server machine, and Check on the client machine. Check drives
a cluster of any size with random configuration changes and leadership
disruptions.

To state correctness properties for the Raft library, a developer can write an
SCW, such as the simplified example shown in Figure 2. The SCW
implements a toy replicated key-value store called kvraft on top of Raft’s
interface. The SCW implements replicas (the RunReplica function, which
ultimately calls r.run()) talking to each other over TCP, keeping durable
state in a file, and restarting from that file after a crash. The key-value
store supports put and get operations through the Raft log,
configuration changes, and leadership transfers; it also takes snapshots of its
state and compacts its log.

The workload in this simplified example is just two operations, put()
followed by a get(), run concurrently with random reconfigurations.
The reconfigurations, as chosen by randomConfiguration(), add or
remove nodes from the Raft cluster, or change the target replica
used by the put() and get() operations. The self-checking
aspect of the workload lies in checking that the get() returns the
value that was supplied to put(), and calling panic() if the
check fails.

#### SCW theorem.

Once the developer writes an SCW, Holt helps them state a theorem about
the SCW, saying that the SCW never fails, which is a broad statement
about the complete execution, including both client-side code, running
as part of the Check() function calling put and get, as
well as server-side code implementing the Raft protocol on the replicas.
For example, we prove the following SCW theorem for the example shown
in Figure 2:

#### Theorem 1 (Raft-SCW).

For every cluster configuration (any number of replicas, their
addresses, data directories, the bootstrap voters, and Raft’s options),
consider the deployment in which

• 
each replica ii runs RunReplica with index ii and the
configuration’s arguments, on a machine that may crash at any step and
restart; and

• 
one client machine, which never crashes, runs Check with the
configuration’s arguments.

Then, in every execution of this deployment, no thread panics or runs
into undefined behavior.

This theorem implies that the get always observes the result of
the put, because Check would otherwise panic. This is a
strong theorem despite its simplicity, because it holds for all
possible executions, regardless of which configuration changes are randomly
chosen, which messages the network loses, how the network partitions, how
threads interleave, or which replicas crash. By stating that
the SCW will not panic for any such choices, the theorem implies
that the implementation of the Raft library must handle all of these
possible events in a way that does not violate the SCW’s check.

An important benefit of the SCW theorem statement is that it is both
easy to understand (it is a statement about an SCW, a set of programs
like the tests developers already write and read, with no sophisticated
logical statements or complex invariants) and powerful (covering arbitrary
developer-chosen properties for all possible executions). Moreover,
SCWs dovetail well with existing end-to-end tests that developers may
write; e.g., our checks for etcd and Kubernetes build on the checks
in these systems’ existing tests. Unlike existing tests, however, the
developer of an SCW does not need to worry about how to force the test
code to execute any particular tricky interleaving, network failure, etc.

#### Linearizability SCW.

The simple SCW shown in Figure 2 checks just two
operations, and they execute sequentially rather than concurrently.
A developer can extend the SCW to capture the expected behavior
of the Raft library in the presence of many concurrent operations,
as shown in Figure 3. Here, the client function
spawns an arbitrary number of clients (nClients), each of them
issuing a random number of operations (nOps), with each operation
randomly being either a put or a get of a random key.
The SCW records the start and end times of each operation, along with the
result of the operation. The top-level function then uses the Porcupine
checker [2] to check whether the observed history
is linearizable, by invoking porcupine.CheckOperations() and calling
panic() if the check fails.

In this SCW, the clients are running in separate goroutines on the same
machine, but still communicate with the Raft cluster over the network.
In the full version of the SCW that we formulate and prove for the
etcd Raft library, the clients each run on a separate machine,
and report the history to a single orchestrator machine, which performs
the Porcupine linearizability check.

1  
// Runs on the client machine (never crashes).
  2  
func Check(d Deployment) {
  3  
…
  4  
var mu sync.Mutex
  5  
var history []porcupine.Operation
  6  
var wg sync.WaitGroup
  7    8  
nClients := randomInt()
  9  
for c := 0; c < nClients; c++ {
  10  
wg.Add(1)
  11  
go func() {
  12  
defer wg.Done()
  13  
nOps := randomInt()
  14  
for i := 0; i < nOps; i++ {
  15  
key := randomKey()
  16  
var in, out any
  17  
start := now()
  18  
if randomBool() {
  19  
val := randomVal()
  20  
in = PutInput{Key: key, Val: val}
  21  
out = put(d, key, val)
  22  
} else {
  23  
in = GetInput{Key: key}
  24  
out = get(d, key)
  25  
}
  26  
end := now()
  27    28  
mu.Lock()
  29  
history = append(history, porcupine.Operation{
  30  
Input: in,
  31  
Call: start,
  32  
Output: out,
  33  
Return: end,
  34  
})
  35  
mu.Unlock()
  36  
}
  37  
}()
  38  
}
  39    40  
wg.Wait()
  41  
ok := porcupine.CheckOperations(kvModel, history)
  42  
if !ok {
  43  
panic("kvraft: history is not linearizable")
  44  
}
  45  
}

Figure 3: A generalized Check for kvraft that issues random
put and get operations from concurrent clients and uses
Porcupine to check linearizability against a sequential key-value
model (kvModel).

We prove a version of the Raft-SCW theorem for this
linearizability-checking SCW, stating that, in every execution of
the SCW in Figure 3, no thread panics or runs into
undefined behavior.

#### 2.2 Theorem implications

Proving the Raft-SCW theorem rules out a wide range of bugs in the
implementation, even though the SCW does not explicitly test for them.
Because the theorem guarantees that no execution can panic or trigger
undefined behavior—across all thread interleavings, network failures, and
crashes—it precludes Go runtime errors (both language-level panics and
explicit internal invariant checks), data races (which Holt’s Go
semantics treat as undefined behavior), interface
misuse and malformed messages (which violate callee or receiver
preconditions), and distributed-protocol or logic bugs that could cause the
end-to-end check to fail.

As a concrete example, proving the Raft-SCW theorem (Figure 3) uncovered a
subtle linearizability bug in etcd’s Raft library: when a configuration
change shrinks the cluster to a single voter and that node wins an election,
Raft’s single-voter shortcut (IsSingleton) answers ReadIndex
(Figure 1) immediately from the new leader’s commit index before
it has committed an entry in its own term. Consequently, a client read can
return a stale index that misses an entry committed and acknowledged by the
previous leader. We reported this bug and our fix was merged upstream into
etcd-io/raft.
Other efforts to find bugs in etcd’s Raft—including etcd’s own
testing, Antithesis’s protocol-level verification [68], and our own experiments
asking LLMs to find bugs without carrying out proofs (§7)—did not find this bug.

The key limitation of an SCW theorem is that it covers only its workload.
For example, if an SCW does not exercise some operations or configurations,
the theorem does not say anything about bugs in those settings.

### 3 The Holt Framework

Figure 4: Overview of Holt.

To allow for stating and proving theorems like Raft-SCW
(Theorem 1), Holt formally defines the behavior of distributed
systems running real Go code and includes natural language hints to help AI
agents prove correctness for codebases that lack internal specifications. Holt (Figure 4) builds on Goose [13],
Perennial [12], and Grove [81] (implemented in
Lean [22] rather than Rocq), inheriting their distributed Go
execution model, their concurrent separation logic (CSL) libraries
and standard-library specs, and Iris’s soundness theorem. Over Grove, Holt introduces an extensible Go-level operational semantics for real-world Go code,
and supports reference implementations for external, unverified libraries.

#### 3.1 SCW theorems for real Go distributed systems

Holt formally defines how real-world Go code executes by translating Go source
code into a formalized language with an operational semantics in Lean. Holt
does this by extending Goose (which did not support real-world Go code) and its
operational semantics to handle complex interface operations, generics,
anonymous struct types with fields, range over strings (decoding UTF-8
runes) and range-over-func iterators, and panic/recover. Holt does not include an operational semantics for reflection or general unsafe Go,
but defines enough unsafe semantics for bbolt, etcd’s embedded
key-value database.

For distributed systems executions, Holt builds on Grove. The operational
semantics of a Go thread executing expression ee (e.g., a function call) on a
machine with state mm (e.g., its heap) in a system with global state gg (e.g.,
the network state) is given by a thread-local transition relation (e,m,g)↝t(e′,m′,g′)(e,m,g)_{t}(e^,m^,g^), defining all possible next states. The semantics also
has a crash transition m↝cm′m_{c}m^, defining the possible states m′m^ of a
machine after a crash (e.g., empty heap, but same files).
For each transition of the distributed system, the semantics nondeterministically selects
a machine and then either (1) picks a thread on that machine and takes a thread-local step according to
↝t_{t}, or (2) performs a crash transition ↝c_{c} on the machine.
By stating theorems
for SCWs under this operational semantics, proofs cover all possible
concurrent interleavings and crashes of machines.

#### 3.2 Proving SCWs with external code

Distributed systems often make use of external libraries for networking,
durability, marshalling, logging, data structures, etc. Holt’s operational
semantics for Go does not define the behavior of many of these external
libraries, because they may rely on unsupported Go features such as reflection or
unsafe, or they may be outside of Go, such as Linux file systems.

To support proving distributed systems built on top of such external libraries,
Holt provides three ways of formally defining the behavior of these unverified
external libraries, as shown in Figure 5.

Figure 5: Holt supports external, unverified code in three ways.

#### Go reference implementations.

Some libraries that cannot be verified with Holt can instead be reimplemented
with a reference implementation in Go, which can be verified. For instance, Go’s
runtime semaphore implementation interacts with the internals of the Go
scheduler, which is not part of Holt’s semantics. As in
Figure 5(a), a Go reference implementation for semaphores can
be built using only atomic operations on integers. This reference
implementation has lower performance than Go’s semaphores (because
Semacquire spins), but its purpose is to serve as an alternate
implementation. This reference implementation can be verified, which allows for
proving code on top of it. One can audit reference models through differential
testing, to make sure that possible behaviors of the original code are also
possible in the reference implementation. Holt currently provides reference
implementations for a number of libraries. These implementations are 8,758
lines of Go code covering 61,889 lines of unverified Go code.

#### Operational semantics extensions.

Holt also supports compositional extensions to the operational semantics
(Figure 5(b)) to define the behavior of external libraries.
Extensions add new state and transitions to Holt’s base operational semantics.
Multiple extensions can be combined together in defining the execution semantics
of a program.

For instance, Holt includes a network semantics for Go’s net library. The
state consists of in-flight bytes, and transitions allow for any in-flight bytes
to be received. This nondeterminism is how SCW theorems with networking cover
all possible network failures.

Holt also includes an extension for files on Linux, at the level of Go’s
os library. This extension’s state consists of a directory tree with inodes
(so open files follow rename and survive unlink, which etcd’s WAL
relies on), file descriptors, in-flight file operations, fsync, file
locks, and read-only mmap (for bbolt). In addition to transitions
describing how these operations execute, the extension defines a crash transition
relation ↝c_{c}, defining all the possible starting states of the file
system after a crash. For each byte, the file tracks all possible post-crash
values, including the last successful fsynced byte and every write since.
Since Holt’s crash transitions may occur at any step, including during recovery from an earlier
crash, this allows SCW theorems for systems using files for crash recovery to cover all possible
ways that crashes might affect a file’s contents.

#### Trusted CSL specifications.

Finally, Holt allows for proofs to make use of trusted CSL specifications for
functions. These are Lean axioms for CSL specifications. For
instance, Holt uses trusted specifications for Go’s gob encoding library
in its proofs of distributed systems. These are challenging to audit
because they are written with CSL, and it is possible to state axioms with
contradictory pre/postconditions. Holt has trusted specifications for
marshalling libraries, gRPC, logging libraries, and functions in external
libraries that use Go features unsupported by Holt.

While using Holt, we start proving SCWs using trusted CSL specifications for
external libraries. Over time, we either verify the library implementation or
replace its specification with a reference implementation or operational
semantics. Initial axioms have often turned out to be false for subtle reasons,
but they let agents make progress, and fixing them has never exposed a bug in a
previously verified function.

#### 3.3 Proving SCW theorems with AI agents

Given an SCW such as Figure 3, Holt provides a generic
top-level theorem stating that no thread panics or runs into undefined
behavior. AI agents then generate the intermediate specs and proofs. Because
Lean checks every proof, developers need only audit the SCW and
any new extensions or axioms they add. CSL makes this tractable for
agents: rather than reasoning directly about global thread interleavings,
network failures, and crashes, an agent proves one function at a time
sequentially using Holt’s ghost-state libraries and Go standard-library specs,
and CSL’s soundness theorem lifts those per-function proofs to the global SCW
theorem.

#### Agent skills for unannotated codebases.

A key challenge in verifying existing systems is that CSL
requires a spec for every function and an invariant for every piece of shared
state, yet codebases like etcd’s Raft library
(Figure 1) have no internal specifications. Holt provides a
“skill” file that guides agents through a staged workflow: first, write specs
only for cross-package interfaces and shared invariants, leaving their proofs
unfinished; second, have a fresh agent review each spec against the code and
its callers (and optionally write Go tests to sanity-check interface behavior)
while the first agent fixes any issues; finally, prove packages in parallel,
one agent per package, writing internal function specs on the fly since a wrong
internal spec affects only proofs within its package and is caught and fixed
quickly.

### 4 Verifying etcd with Holt

etcd is an open-source
distributed key-value store analogous to Chubby [10]
and ZooKeeper [45]. We picked it as a challenging
target because it is a large, complex, widely used distributed system
whose correctness matters. As shown in Figure 6, etcd is
implemented as a replicated state machine using Raft [67]
and provides a multi-version key-value store with transactions and watches.

Figure 6: The major components of etcd.

etcd is critical infrastructure: standard Kubernetes clusters,
including the managed Kubernetes services of several major cloud providers,
store all of their state in etcd. Every Kubernetes object, from
pods to secrets, is a key in etcd; controllers learn about changes
through watches that the Kubernetes API server relays from etcd,
and update objects with transactions conditioned on etcd revisions.
A stale read or a missed watch event can cause a controller to act on
outdated state or not act at all, and a lost write silently discards a
change to the cluster.

The etcd developers take correctness seriously. They document precise
guarantees for each API [34], they maintain a suite
of robustness tests that run etcd clusters under injected failures and
check the resulting histories for linearizability [36];
etcd has also been analyzed by Jepsen [51].
Nonetheless, serious bugs continue to surface, such as data
inconsistency between members [31], stale
reads [33], and watches that deliver old
events [32]: testing explores only some executions, and
the bugs that remain occur in rare interleavings of failures, concurrent
requests, and background tasks. By covering every execution, formal
verification can eliminate all bugs covered by the SCW theorems.

| System component |
| SCW: cluster, workload, and checked property |
| SCW lines of Go |
| Verified lines of Go |
| Lines of proof |
| Axioms |
| k8s storage |
| Kubernetes’ storage layer and compactor on etcd, no crashes |
| 3,567+1,513 |
| 32,007 |
| 956,913 |
| 138 |
| etcd |
| members that do not crash, clients, and network faults |
| 3,726+811 |
| 31,056 |
| 956,633 |
| 127 |
| key-value |
| linearizable operations |
| 1,282+811 |
| watch |
| watches and the watch cache deliver exactly the writes, in order |
| 502 |
| lease |
| lease reads, catch-up, and expiry |
| 166 |
| auth |
| forbidden requests are refused and reveal nothing |
| 505 |
| raft |
| crashing kv replicas; proposals, reads, and reconfiguration |
| 346+79 |
| 7,741 |
| 225,671 |
| 0 |
| mvcc store |
| 2 members’ stores under every store operation |
| 1,426 |
| 12,583 |
| 353,388 |
| 24 |
| raft TLA+TLA^{+} tracing |
| Raft nodes’ traces conform to etcd’s TLA+TLA^{+} model of Raft |
| 353+2,109 |
| 7,460 |
| 235,184 |
| 0 |
| raft Antithesis tracing |
| crashing Raft nodes’ traces conform to Antithesis’s model |
| 1,618+2,277 |
| 7,733 |
| 266,436 |
| 0 |
| wal |
| etcd’s WAL on a crashing node, checked against a reference model |
| 720+349 |
| 6,147 |
| 172,119 |
| 6 |
Figure 7: 
The SCW theorems for etcd, with the lines of Go used to state each
SCW, the lines of Go code proven for each SCW’s theorem, and the lines of
Lean proof.
For SCW, XX+YY indicates an SCW with a Porcupine, TLA+TLA^{+}, or reference model, where XX
is the lines of code for the SCW, together with YY lines of model.
Verified lines of Go counts the lines of Go code invoked by the SCW,
including the SCW itself as well as the existing code from etcd, Raft,
bbolt, Kubernetes, third-party libraries, and the Go standard library itself.
Axioms counts the number of trusted CSL specifications.

#### 4.1 Theorems

We proved several SCW theorems for etcd and its components, as
listed in Figure 7. These SCWs cover the core etcd
API [34], comprising key-value operations, watches,
leases, and authorization, and include the operations exercised by
etcd’s and Kubernetes’ own robustness tests. The SCWs are not
limited to checking linearizability; they also check authorization,
crash recovery, and protocol conformance. Although the SCWs
are stated in a small number of lines of code, their proofs cover a much
larger amount of code.

All proofs of these SCW theorems were written by AI agents (Claude Code).
The verification effort took about 87 days, including improvements to
Holt along the way. We directed the agents, made design decisions
for complex APIs (such as the Raft library), and reviewed the SCWs.

#### Kubernetes etcd3 storage.

The Kubernetes storage SCW is inspired by the library’s existing robustness test
TestCorrectness. Whereas TestCorrectness is a single-process
integration test, our SCW runs multiple etcd members, each with its Raft
node, apply loop, multi-version store, storage backend, and gRPC server, and
runs Kubernetes clients that build on etcd’s client library.
The clients nondeterministically invoke operations to create, read, update,
and delete objects using the Kubernetes API, covering the same kinds of
operations covered by the original TestCorrectness. The SCW also runs
concurrent compactors, which are threads that run on each Kubernetes API server
and coordinate to periodically compact etcd’s multi-version state. The SCW
checks for linearizability of reads and writes using a Porcupine model of
the storage API, and it checks that compaction does not cause any reads at the
latest revision to fail due to a “compacted” error.

Executions of this SCW cover all possible concurrent interleavings and network
behavior, including a buggy execution that agents discovered in which two
snapshots sent from a leader to a follower in quick succession cause the
follower to panic. etcd handles snapshots with two concurrent threads. One
thread interacts with the Raft library and clears out old snapshot files when it
learns of a new snapshot. The second thread loads new snapshot files into
memory. When two snapshots are delivered to a follower by the network in quick
succession, it is possible that the first thread handles both snapshots before the
second thread is interleaved. In this case, the first thread deletes the file
for the first snapshot because it sees a newer snapshot. The second thread
attempts to read it and panics because the file is no longer on disk.

Note that the SCW itself is not focused on etcd snapshots: the SCW simply
starts servers and invokes client operations using Kubernetes’ API. But because the
implementation uses snapshots and theorems about SCWs cover all
possible interleavings and network behavior irrespective of their likelihood,
this buggy execution is ruled out by a proof of the SCW (after applying a fix
for this bug in the implementation).
The ability to rule out bugs across large implementations is what makes
SCW theorems powerful.

#### etcd.

While the Kubernetes SCW implicitly covers parts of etcd, it only
uses a limited subset of the core etcd API. To gain better
coverage of other etcd features, we implemented a more general SCW
for etcd. This SCW runs multiple server and client machines that
do not crash, and exercises key-value operations, watches, leases,
and authorization.

To exercise the key-value API, the etcd SCW invokes random KV
operations, including gets, range reads, puts, deletes, and transactions
with multiple keys and multiple kinds of comparisons. An orchestrator
machine collects the requests and responses across multiple client
machines, which each pick random operations to invoke on the servers.
After the clients are all done running a sequence of random operations,
the orchestrator program uses Porcupine to check for linearizability of
the etcd request-response trace. This Porcupine check relies on a
Porcupine model that tracks each key’s value, version, and modification
revision, along with the store’s revision, and allows a write that returned
an error to take effect later, at most once, or never. By performing
the linearizability checks from the client’s perspective, this SCW also
exercises the client-side cache library, which uses etcd’s watch
mechanism for updating the cache.

Covering the cache library with the SCW is useful for two reasons: it
checks that the cache itself is correctly implemented and it also
implicitly checks that etcd handles watches correctly. Proving this
SCW helped find a bug in which a server sent a progress notification to
a newly created watch before sending the actual events that occurred
earlier. This occurs when there are two watches sharing a single gRPC
stream. For each stream, the server uses one Go channel as a queue for
creation responses and another channel as a queue for KV events, all of
which are waiting to be sent to the client. If a new watch is created
while a progress notification is already queued in the event channel,
it is possible for that watch’s creation response to be sent first. The
client then expects that any future progress notification would also
cover this new watch. However, the progress notification was enqueued
before the new watch even existed, and thus does not guarantee
anything about the new watch. When it arrives, the client concludes
that the new watch is up-to-date, despite missing events.

In addition to linearizability, the SCW also checks etcd’s
authorization mechanism. The SCW sets up users and permissions with
authorization disabled, then enables it. Several clients act as attackers
(one sends no token, and one sends a forged token), and several other
clients act as honest users. The clients issue random key-value
operations, both inside the protected key range and outside of it.
The SCW checks that every request prohibited by the permissions fails,
and that every reply contains only keys allowed to be read.

The authorization check in the SCW also caught bugs. For example, when
a client calls LeaseTimeToLive, the server returns the lease’s
remaining time-to-live and, optionally, the names of the keys attached
to the lease. Since a lease can hold keys put by different users, the
server first checks that the caller may read every key attached to the
lease in its local lease table. It then looks up the lease again (on a
follower, in the leader’s table) and returns whatever keys it finds
then. If another user attaches a key to the lease in between, or the
follower has not yet applied that put, LeaseTimeToLive returns the
name of a key the caller may not read. The SCW asserts that no reply
reveals such a key, so proving it required a fix that checks the keys
actually returned.

#### Raft.

The etcd SCW does not invoke etcd cluster membership changes and
does not exercise crash recovery. To check these features,
we developed an SCW specifically for Raft, by developing a simple
key-value application built on top of Raft, along the lines of
Figure 3. This SCW helped find and fix bugs related
to membership changes as discussed in §2.

#### Raft TLA+TLA^{+} trace validator.

While the Raft SCW covers end-to-end correctness, it does not ensure that the
implementation actually follows the Raft protocol. Deviations from Raft could,
for instance, cause liveness problems, which we do not verify.
The etcd Raft developers instrumented their Go implementation to emit traces
and used TLC [97] to validate those traces against a TLA+TLA^{+} model of
Raft. We developed an additional SCW to check protocol conformance with
a Go trace checker based on the TLA+TLA^{+} model.

The SCW proof did not uncover new bugs in Raft’s protocol logic, but it did
uncover several issues in the TLA+TLA^{+} model itself. For instance, some
of the stated TLA+TLA^{+} invariants were incorrect. One such invariant
(LeaderCompletenessInv) checked for Raft’s leader completeness
property by checking that if entry ee is committed on some server,
and if some server ℓℓ is a leader in a term higher than ee’s term,
then ℓℓ’s log contains ee. This property is actually false of the Raft
protocol. For instance, an entry from term 11 can be committed for the
first time by term 33’s leader while the term 22 leader, which has
not heard about term 33, lacks the entry. The invariant incorrectly
required the term 22 leader to contain the entry.

#### Raft Antithesis TLA+TLA^{+} trace validator and durability.

We also developed and proved an SCW for another TLA+TLA^{+} model and trace checker
for Raft developed by Antithesis [68]. Our Raft SCW
found three bugs in the Raft library that were not reported by Antithesis.

However, the Antithesis checker found a bug in the Raft library that
our SCW did not find. This bug required persisting Raft log entries and
crashing before persisting an update to the Raft commit index. Our SCW
for Raft only persisted entries and the commit index together, so it was
possible to prove the SCW without fixing this particular bug. In fact,
while developing the SCW and working on the proofs, our AI agents flagged
the potential problem. We incorrectly believed that the Raft library
required its users to persist the entries and commit index atomically,
so we decided to prove an SCW that persisted durable state all at once.
Once we saw the Antithesis bug, we realized that Raft actually intended to
support fine-grained durability, like in the Antithesis test. We improved
our SCW to persist state at a finer granularity, writing protocol state
and entries one at a time.

#### wal.

etcd uses a write-ahead logging library (wal) to durably store
Raft protocol state including client operations, so servers can recover
from crashes. We wrote a specialized SCW to prove that the write-ahead
log is crash-safe, which provides an easy-to-audit correctness property for
wal.

The SCW for wal runs on a single machine that can crash and
restart at any time. To check that wal correctly persists data,
the SCW uses a separate history file to durably record all started
wal operations and a bound on those that wal acknowledged
as persisted. This separate history file is written by the SCW using
simple whole-file writes (using rename() to achieve atomicity). This
allows the SCW to check that after a crash and restart, wal has not
lost state that was acknowledged to a client and that wal
does not contain operations that were never requested by the client.

This SCW helped find subtle crash behaviors of wal, such as a bug that
caused stale log entries to reappear in the Raft log after crash recovery.
When leadership changes in Raft, old log entries sometimes conflict with
new entries or snapshots from the new leader and are discarded. wal’s
recovery procedure normally discards these entries correctly, but if
the conflict happened at or below the index of a snapshot, wal
incorrectly kept entries that should have been deleted.

#### Gaining confidence in Porcupine.

Many of the etcd SCWs use Porcupine to check for linearizability.
Porcupine implements a tricky backtracking search with memoization. To gain
confidence that Porcupine correctly checks linearizability, we proved a theorem
that Porcupine succeeds if and only if its recorded history is linearizable with
respect to the model.

#### 4.2 Code changes to prove theorems

To prove the SCW theorems, our agents made a number of changes to the
etcd implementation, as shown in Figure 8. Some of
these were necessary for Holt to translate the code without changing
its behavior: naming embedded fields and type aliases in etcd’s
client and cache, and, in bbolt, replacing uintptr arithmetic with
unsafe.Add and unsafe.Slice. Other changes were necessary
to fix bugs, which would have otherwise made the theorems unprovable.
Some of these fix bugs that an agent reproduced with a failing Go test;
the others fix defects not reproduced by a Go test, most often in recovery
from a crash (e.g., a missing fsync of a directory after creating
a file in it) or on an error path that panicked. Finally, some changes
fix bugs that agents found in the course of verification, but which did
not require fixing in order to prove the correctness theorems. These
included liveness bugs, bugs in behavior that the specification allows
either way, and bugs in code or situations that the theorems do not cover.

| Change |
| etcd |
| Raft |
| bbolt |
| Bug fixes to satisfy the proof |
| with a failing Go test |
| 18 |
| 3 |
| 1 |
| no failing Go test: crash recovery |
| 10 |
| – |
| – |
| no failing Go test: other |
| 11 |
| – |
| – |
| Bug fixes not necessary for the theorem |
| with a failing Go test |
| 2 |
| – |
| 3 |
| no failing Go test: crash recovery |
| 5 |
| – |
| 1 |
| no failing Go test: other |
| 5 |
| 1 |
| 2 |
| For translation; same behavior |
| 8 |
| – |
| 5 |
| Total |
| 59 |
| 4 |
| 12 |
Figure 8: Changes in our verified forks of etcd, Raft, and bbolt.

A number of these bugs have been fixed in the upstream version of etcd
after we reported them and suggested verified fixes. Other bugs were
not significant enough for developers to fix yet (and some of them we
assumed the developers would not be interested in fixing, and did not even
report, based on our prior interactions with the developers), such as a
panic from overflow caused by 2312^{31} concurrent watches.

### 5 Verifying other distributed systems

To demonstrate the broad applicability of Holt beyond etcd, and the effort
required to apply it, we also verified the HashiCorp Raft library, as well as
seven existing research prototypes of systems papers, as shown in
Figure 9. CRAQ and VR are third-party implementations, and the
rest are the papers’ own artifacts (EPaxos is a corrected version from the
SwiftPaxos artifact). Another research group independently applied Holt to
their georeplicated transaction system, shown as Anonymous in the table, since
it is under submission.

| System |
| Protocol |
| SCW lines of Go |
| Verified lines of Go |
| Lines of proof |
| Axioms |
| Hours |
| Tokens |
| hashicorp/raft [67, 42] |
| Raft, used by Consul, Nomad, and Vault |
| 626 |
| 9,323 |
| 139,545 |
| 1 |
| - |
| - |
| CRAQ [88, 73] |
| chain replication with reads at every node |
| 557 |
| 4,770 |
| 90,070 |
| 6 |
| 3.4 |
| 1.0B |
| VR [59, 83] |
| primary-backup with view changes |
| 523 |
| 3,256 |
| 69,348 |
| 0 |
| 3.5 |
| 1.4B |
| Rabia [70, 69] |
| randomized leaderless agreement |
| 547 |
| 4,873 |
| 74,029 |
| 13 |
| 6.0 |
| 2.3B |
| EPaxos [65, 46] |
| leaderless consensus with recovery |
| 260+223 |
| 6,021 |
| 146,882 |
| 3 |
| 7.8 |
| 3.2B |
| QuePaxa [87, 23] |
| consensus without timeouts on the critical path |
| 509+210 |
| 6,540 |
| 107,262 |
| 28 |
| 4.0 |
| 2.2B |
| Gryff [9, 8] |
| ABD registers with RMWs via EPaxos |
| 356+172 |
| 7,191 |
| 160,178 |
| 4 |
| 8.4 |
| 4.5B |
| SwiftPaxos [79, 46] |
| fast path for non-conflicting commands |
| 610 |
| 10,426 |
| 182,598 |
| 12 |
| 24.5 |
| 6.5B |
| Anonymous |
| georeplicated transactions |
| 872 |
| 7,520 |
| 175,051 |
| 0 |
| - |
| - |
Figure 9: SCW theorems proved for other distributed systems; notation is
the same as in Figure 7. The last two columns show the
time and tokens required to prove the SCW using Claude Code with Opus 5.5.

#### HashiCorp Raft.

The HashiCorp Raft library is used in production systems. Its SCW runs
six servers, five clients, and an orchestrator that issues random membership
changes, leadership transfers, and snapshots, and checks the clients’ writes and
reads with Porcupine. We prove that it never fails with servers that can crash
at any time and recover from files.

The proofs required 19 changes to the library, each with a Go test that
fails. For example, a candidate counts votes against the configuration
it had before its pre-vote, so two leaders can be elected in the same
term; and persistVote writes a vote’s term and candidate separately,
so after a crash between the two writes a server can vote twice in one
term, letting a stale candidate overwrite a committed entry.

#### Research prototypes.

To evaluate the effort required to apply Holt to prove SCW theorems, we picked
papers that propose distributed-system protocols and have public Go
implementations. These papers cover tricky protocols and optimizations:
leaderless consensus with recovery (EPaxos), fast paths for non-conflicting
commands (SwiftPaxos), randomized agreement (Rabia), consensus without timeouts
on the critical path (QuePaxa), and reads at every node of a replication chain
(CRAQ). None of their implementations were written to be verified.

We wrote one SCW template, 319 lines of Go, in the style of
Figure 3, that is generic across all of these systems,
since they all have a similar client API. For each specific system, we
then wrote a short adapter that connects the generic SCW to the specific
system’s API.

For each system’s SCW, we ran an agent with the task of proving the
SCW theorem. The agent was isolated in a container to ensure that it
could not look at other proofs, such as etcd or the other research
prototypes. We analyzed the code changes proposed by the agents,
and applied the fixes to our copy of each system’s code, as shown in
Figure 10. We then ran the agents a second time,
giving them access to the fixed code, but none of the other results of the
previous agents (such as their previous proofs). Figure 9
reports the number of hours it took this second agent to write the SCW
proof from scratch and the number of tokens it used.

| System |
| Bugs |
| Fixes |
| CRAQ |
| 9 |
| 21 |
| VR |
| 13 |
| 21 |
| Rabia |
| 8 |
| 15 |
| EPaxos |
| 15 |
| 31 |
| System |
| Bugs |
| Fixes |
| QuePaxa |
| 9 |
| 11 |
| Gryff |
| 14 |
| 29 |
| SwiftPaxos |
| 24 |
| 42 |
| Anonymous |
| - |
| 19 |
Figure 10: Number of fixes to the research prototype implementations
(changes to code to make the SCW provable), and number of bugs found
that could be triggered from the top-level client API.

In addition to these seven research prototypes, another unrelated research
group proved an SCW for a georeplicated transaction system using Holt,
without our help. Those researchers had no prior experience with
verification, but were able to write a detailed SCW and prove it using
Holt, finding subtle bugs in their recovery protocol in the process.

#### Verifying etcd pull requests.

To evaluate the effort required to adapt the proofs over time, we took
all 366 pull requests open against etcd on one day, and for each
one ran an agent tasked with proving the etcd SCW theorem for the
PR’s code, without changing the theorem.

| Outcome |
| PRs |
| Median time |
| No verified code changed |
| 211 |
| – |
| Re-proved, no proof changes |
| 40 |
| 13 min |
| Re-proved |
| 89 |
| 48 min |
| Re-proved with new axioms |
| 14 |
| 86 min |
| Found a bug or a broken axiom |
| 10 |
| – |
| Required Holt framework change |
| 2 |
| – |
Figure 11: Re-proving the etcd SCW theorem for 366 open etcd pull requests.

Figure 11shows the results. Most PRs changed no code that the
theorem covers, such as documentation or tooling changes, or experimental
packages not covered by the SCW.
Of the remaining 155, the agent re-proved the theorem for 143,
most within an hour; the largest, which threads request IDs through the
server’s request path, took 8 hours. For 6 PRs, the proof attempt
instead exposed a problem: five had bugs, which the agent confirmed
with a failing Go test, and one did not compile. For another 4 PRs,
the agent gave up because the PR changed an assumption of one of our
axioms (for example, turning on Raft’s asynchronous storage writes by
default, which our axiom assumes does not happen).
The remaining two PRs both added a sync.Map field to
rafthttp.Transport, whose underlying internal/sync.HashTrieMap
type was not supported by Holt’s Go library.

### 6 Performance of verified systems

Proving the distributed systems case studies required us to make many changes to
the implementations as we found issues. To avoid making changes that disable
important optimizations (e.g., by using locks that eliminate useful
concurrency), we evaluated the performance before and after our changes for
systems that include benchmarks. In some cases, the initial fixes we proved
resulted in lower performance, but we were able to use AI agents to quickly
re-prove an alternate fix maintaining more of the original system’s performance.

#### 6.1 Verified etcd performance

| In memory |
| EBS |
| Workload |
| Clients |
| Tput |
| p99 |
| Tput |
| p99 |
| put, sequential keys |
| 1 |
| 1.01 |
| 1.01 |
| 1.00 |
| 1.01 |
| put, random keys |
| 1 |
| 0.98 |
| 1.02 |
| 1.00 |
| 1.01 |
| put, sequential keys |
| 1000 |
| 0.98 |
| 1.01 |
| 0.99 |
| 1.02 |
| put, random keys |
| 1000 |
| 1.01 |
| 1.01 |
| 1.00 |
| 1.01 |
| txn-put |
| 1 |
| 0.97 |
| 1.02 |
| 0.99 |
| 1.00 |
| txn-put |
| 1000 |
| 0.96 |
| 1.04 |
| 0.98 |
| 1.01 |
| linearizable read |
| 1 |
| 0.99 |
| 1.02 |
| 1.00 |
| 1.03 |
| serializable read |
| 1 |
| 0.99 |
| 0.99 |
| 0.99 |
| 1.00 |
| linearizable read |
| 1000 |
| 1.01 |
| 0.99 |
| 0.99 |
| 1.03 |
| serializable read |
| 1000 |
| 0.99 |
| 1.00 |
| 1.00 |
| 1.01 |
| watch (event latency) |
| 1 |
| — |
| 1.02 |
| — |
| 1.06 |
Figure 12: Verified etcd relative to upstream (verified/upstream): throughput
(higher is better) and 99th-percentile latency (lower is better), with each
member’s data in memory (tmpfs) or on EBS. Medians of 5 runs.
1000 clients share 100 connections. The watch benchmark issues puts at a fixed
rate, so its throughput is not meaningful; its latency is from a put to the
event’s delivery to every watcher.

We compare upstream etcd against etcd built from the code we verified,
using etcd’s benchmark tool with the workloads of its performance
guide [35]: puts, transactional puts, reads, and watches.
Experiments run either 1 client or 1000 clients over 100 connections, and all
use 8-byte keys and 256-byte values. Three members run on one 16-core machine,
each pinned to 3 cores, with the benchmark on the other 7. Each member’s data is
either in memory (tmpfs), which removes the cost of fsync and so exposes
the CPU cost of the fixes, or on an EBS volume shared by the members.

Figure 12shows the ratio of performance of our fixed version
against upstream etcd. Throughput of our code was within 5% of
upstream in every configuration (0.96 for transactional puts with 1000 clients
in memory). The benchmark’s client is upstream, so our fixes to the client
library are not measured.

#### 6.2 Performance of automatic verified artifacts

| First proof |
| Final proof |
| System |
| Configs |
| Worst |
| Others |
| Worst |
| Others |
| Costly fix |
| Re-proof |
| Rabia |
| 11 |
| 0.60 |
| 0.61–1.91 |
| 1.03 |
| 1.11–20.4 |
| locked poll of a slot’s decision |
| 45 min |
| EPaxos |
| 24 |
| 0.39 |
| 0.86–1.00 |
| 0.76 |
| 0.89–1.01 |
| executor holds replica lock per scan |
| 56 min |
| SwiftPaxos |
| 12 |
| 0.61 |
| 0.93–1.01 |
| 0.70 |
| 0.96–1.04 |
| accept in dependency order |
| 76 min |
| QuePaxa |
| 6 |
| 0.99 |
| 1.00–1.00 |
| — |
| — |
| — |
| — |
| Gryff |
| 8 |
| 0.97 |
| 0.98–1.00 |
| — |
| — |
| — |
| — |
Figure 13: Throughput of verified systems relative to the released versions.

We measure the five research systems whose artifacts include a benchmark,
comparing the released code with the verified code. All processes run on one
16-core machine (servers on 10 cores, clients on 6); wide-area network
benchmarks use a simulated uniform round-trip delay.

Figure 13shows the results. QuePaxa and Gryff lose at most 3%. For
each of the other three systems, we measured the cost of fixes likely to cause
performance problems. We then designed and benchmarked a faster alternative for the
costliest fix and had an agent re-prove it.

For both EPaxos and Rabia, the fixes we improved use a lock to avoid a data
race. For Rabia, our fix has a server thread repeatedly acquire a slot’s lock to
poll for its outcome, causing contention; the improved fix uses Go channels to
wait for an outcome to be set. This final fix results in better performance than
the upstream code because it does not waste CPU busy-waiting. For EPaxos, our fix has
executors hold the replica lock for the whole scan of a dependency graph; the
improved fix releases the lock after scanning each root, allowing other threads
to process messages in between.

When there are few conflicts, the rest of our verified EPaxos’s cost comes from larger
fast quorums than the original EPaxos. EPaxos’s recovery does not correctly
handle its smaller fast quorum sizes, so our verified version uses a fast
quorum size of 4 rather than 3 out of 5. EPaxos* [80] fixes
EPaxos’s recovery in a way that permits the smaller fast quorum, though we did
not verify EPaxos*.

Finally, for SwiftPaxos, our original fix requires followers to delay accepting
a command until all its dependencies are accepted or committed. Interestingly,
the original code has a TODO comment to check this property and a note that it
“seems to be satisfied already”. In our improved fix, when a follower accepts
a command, it immediately checks the commands waiting for it rather than handing
off the check to a separate thread; it also avoids sending redundant messages
when commands have to wait.

### 7 Related work

This paper argues for using self-checking workloads (SCWs) as the basis for
stating correctness theorems for distributed systems and proving that the checks
in SCWs always succeed. SCWs are similar to tests that have shown up in various
prior work on bug finding; our primary contribution lies in showing that it is
possible to prove theorems about end-to-end SCWs for realistic distributed
systems.

#### Reference models as specs.

Amazon’s ShardStore [4] uses reference models written in
Rust as specifications for “lightweight formal methods”, and checks
that ShardStore’s concurrent executions are linearizable with respect to
its reference model, similar to how SCWs use Porcupine [2]
to check for linearizability. For S3 Express One Zone, Amazon validated the
sequential behavior of the S3 API against a reference model using
model-based testing [47]. The main difference is that
this paper’s SCW theorems prove that the SCW never fails for all
possible interleavings, whereas the prior work on S3 checks the
executions that are explored during testing and model checking.

#### Distributed testing and model checking.

etcd’s own robustness test suite [36]—along
with Jepsen [51]—runs randomized client
workloads against a cluster under injected crashes and network
partitions and checks the resulting histories for linearizability using
checkers such as Porcupine. etcd’s robustness tests were an
inspiration for SCWs: an SCW takes the same kind of end-to-end
self-checking workload, but instead of testing only sampled runs, Holt proves that the workload never fails for all possible executions.

In general, distributed systems testing
frameworks that run SCWs [98, 26, 24], model
checkers [95, 50, 56, 85, 40],
and runtime trace validators [44, 27] explore some system
executions; Holt proves correctness across all executions.

#### Test oracles.

An SCW requires some form of check to determine whether an observed behavior was correct.
The problem of deciding if an output is correct is known more generally as the test oracle problem in software testing [3].
One can write this kind of check by hand [64], but for some properties, this may be challenging.
One approach to address this is differential testing [62], which compares results across implementations or configurations.
Another approach is metamorphic testing [18], where the system is run twice, first on some input and then on a transformed version of that input whose output should relate to the first’s in a known way.
These have been extensively applied to fuzz testing of compilers and databases, whose outputs are hard to check [96, 82, 77, 76, 48, 37].
These techniques also apply to SCWs.

#### Tests as theorems.

There is substantial prior work that connects executable tests to
theorem statements. Parameterized unit tests [89] treat
a test with inputs as a specification that holds for all inputs, and
symbolic execution checks a test harness’s assertions over all
inputs [11]. At AWS, engineers have written test-like proof
harnesses that a model checker checks for all inputs, up to a
bound [20, 25]. In proof assistants, the
properties that property-based tests check are themselves theorem
statements [71], and recent work turns real-world
property-based tests into Lean theorems [30] and
fuzz tests into proofs that the code never crashes [61].
Other work uses one executable specification both to test and to
verify an implementation, such as a networked key-value
server [52] and the Cedar authorization
language [28].
This paper extends this approach to distributed systems, where SCWs
capture global properties such as linearizability and access control.

#### Most general clients.

One of the challenges in specifying and verifying libraries is that they are not
complete programs that run in isolation, and so their correctness depends upon
interactions with clients.
To account for this, it is common to combine the library with a client to
obtain a program that can be run end-to-end and then apply a verification technique to
this combined program [7, 60].
However, a particular client may not exercise all aspects of a library.
To address this, one can instead use a most general client [78, 1, 29]
or most general environment [21],
which nondeterministically invokes a sequence of operations of the library.
In some cases, this most general client is a theoretical idea used in proving theorems
about a verification technique [39, 58, 5]; in other cases
it is an explicitly constructed program used in the verification of a library [1, 90].

Like a most general client, a good SCW should try to cover the full range of a system’s possible uses.
Holt’s execution model and theorems cover all possible orderings of concurrent operations, network failures, and crashes, so a developer just needs to focus on ensuring that their SCW adequately invokes the range of operations of the system.

#### Distributed system verification.

There has been substantial prior work on verifying distributed systems
at the protocol level, including work by Amazon on using TLA+TLA^{+} for verifying protocols [66].
A limitation of protocol-level verification is that there can be gaps between the model of the protocol and an implementation.
Recent work has sought to use agents to automate the process of developing protocol specifications and refining them against code implementations.
For example, AWS Project C2 [6] uses an iterative approach to update an agent’s specification as it finds mismatches with an implementation.
Antithesis verified
a TLA+TLA^{+} model of etcd’s Raft and used simulation testing to iteratively compare the model to traces produced by Raft [68].
Specula [19] applied an agentic iterative loop to develop TLA+TLA^{+} models for a wide range of systems.
While these approaches build confidence in protocol designs and can uncover deep bugs in implementations, they
do not formally prove the implementation correct. For example, verifying
etcd’s Raft implementation found several subtle bugs missed
by both Specula and Antithesis.

Prior work on formal verification of distributed and storage system
implementations has
focused on verifying clean-slate code written with verification in mind,
typically as part of the verification project [81, 16, 43, 91, 93, 57, 15, 14, 41, 17, 55, 75, 74, 63, 86]. Many of these projects are, of
course, motivated by real-world systems, but tend to encapsulate the
core verification challenges in a clean-slate implementation, such as the
work on verifying Kubernetes controllers [84].
A key difference in this paper is that we verify existing distributed systems, which were not written
for verification, and which therefore do not come with the intermediate
specs and abstractions that a system co-designed with its proof has.
Pereira et al. [72]
faced a similar challenge in verifying the SCION router. Working before AI agents, they report
roughly 2.7 person-years to annotate and verify the existing Go implementation
with Gobra [92] and an estimated 2–3 person-years to develop and verify protocol models
in Isabelle/HOL.

#### Agentic verification.

There has been substantial recent work in using agents to help write
formal proofs (and formal specifications) [38, 49, 94, 61]. Although agents can
write proofs that are validated by proof checkers such as Lean and Rocq,
it is important to have confidence in the top-level theorem statement.
SCWs address this by providing short, easy-to-understand top-level theorems. Much like prior work, we also
demonstrate that agents are highly effective at writing proofs, including
being able to prove many research distributed systems with zero developer
input (§5).

#### Agentic bug finding.

One approach to finding bugs in distributed systems is to simply ask
an LLM agent to find bugs. Broadly speaking, bug finding is effective
at finding bugs without having to precisely formulate a specification,
but gives no guarantee whether more bugs remain. Formal verification, such
as proving an SCW, guarantees that no more bugs remain within the scope of
the theorem.

To gain a quantitative sense for this, we took the bug fixes that
were necessary to satisfy our SCW theorems for etcd, EPaxos, and
SwiftPaxos—39, 15, and 24 bugs respectively—and for each of the bugs,
we ran a Claude Code (Opus 5.5) agent tasked with finding bugs in the
specific function where we fixed that bug. Claude found a median of 24,
9, and 12 bugs in these systems respectively. Claude never found 5 bugs
in EPaxos and 11 bugs in SwiftPaxos, largely in the two systems’ recovery
(8) and in SwiftPaxos’s reuse of pooled descriptors (5), where the proofs
used a protocol invariant or an ownership argument. For etcd, the
agents had the most trouble with bugs involving concurrency
and asynchronous storage. More powerful models or higher effort levels
can find more bugs, but a key difference with formal verification is
knowing when to stop looking for bugs in a particular scope.

### 8 Conclusion

Self-checking workloads (SCWs) let developers state end-to-end
correctness properties for distributed systems as executable tests,
and Holt enables developers to prove that their SCWs never panic for all
possible executions, including thread interleavings, network partitions,
and machine crashes. We formulated and proved SCWs for two widely used
and extensively tested production systems, etcd and the HashiCorp Raft
library, finding and fixing dozens of bugs. AI agents can handle virtually
all of the proof effort: they
proved SCWs for seven research prototypes (3,000 to 10,500
lines of Go each) in 3 to 25 hours, with almost no developer input.

### Acknowledgments

We thank the etcd developers, especially Marek Siarkowicz, for discussing
the bugs we reported, reviewing our fixes, and maintaining a code base and test
suite that made this work possible. We also thank members of the MIT PDOS group
for feedback that improved this paper. This work was supported by NSF awards
2318722, 2319167, 2319168, and 2524668.
