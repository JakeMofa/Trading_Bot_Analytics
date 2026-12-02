# Benchmark recovery qualification — December 2, 2026

Entry point: [master checkpoint](INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth).
Live progress: [milestones](../MILESTONES.md).

## Current state

Release `.20` is deployed on exact source `0d22323f`; normal CD
46970126418, native READY_OFF, scoped hosted authentication and proof rebind
passed. The structured worker is running. Supported watch admission restored
collection on the same B at epoch 17; three fresh feeds are visible and new
canonical records from all three sources match hosted readback exactly.
Initial observations show the same session renewing and 23.54 ACKs/s across
195.470s, with pending falling 52→40. Sustained operation beyond 77 minutes
and representative growth/72-hour acceptance remain pending.

Controller `20760890` uses the qualified 1200/480/1710 policy. A and all
20 historical generations are retained; B's original start time is unchanged.
The pre-admission READY_OFF capture matched all 22 catalog entries and
14 non-generated outbox origin maps. Ten global inventory changes across
authorized generated CD work were recorded explicitly; global equality was
not claimed. Raw retirement remains OFF and production is unchanged.

## Measured evidence

- The original raw sort failedSQLSTATE53400 at the64MiB temporary-file guard.
- Native-range repair completed one actual full eleven-table inventory and
 22-generation catalog in237.260s: raw54.696s, full outbox140.163s.
- Combined compact sorting and full-row serialization completed one inventory
 in166.452s with the same exact inventory digest: raw25.994s, outbox136.225s.
 The second pass hit the existing aggregate deadline during outbox hashing.
 There was no post-catalog, second complete digest or restoration receipt.
- Normal deployment makes three full inventories plus a separate ACK digest.
 Applying measured phases projects635.581s for those checks alone. This is an
 estimate, not a timed normal deployment. Earlier smaller-volume CD took315s;
 individual build, startup and smoke timings were not separately recorded.

[Sanitized measurements](evidence/benchmark-raw-inventory-sort-2026-12-02.json).

The follow-up3-page profile selected the fast serializer but found it slower
on every sampled page. Its page hashes matched. Keep the original native
full-row serializer in the release. Empty-channel roundtrips were about1ms;
independent SQL plans returned PostgreSQL buffer hits with no shared reads.
This does not establish cold/full-ledger I/O or one-way network timing.
[Profile results](evidence/benchmark-outbox-page-profile-2026-12-02.json).

## Qualified bounded policy — installed on Benchmark

| Clock | Existing Benchmark | Candidate Benchmark |
|---|---:|---:|
| Complete deployment work |600s|1200s|
| One recovery attempt |300s|480s|
| SSH deployment transport |930s|1710s|
| CD job |18min|31min|

Transport includes work+recovery+30s. Job overhead remains150s. Benchmark entry
uses the actual1200s work clock and at most one fresh480s recovery. Standalone
leave uses480s. Existing2GB PP remains600s work/180s recovery/810s transport.
SQL19s,64MiB temporary files,2MiB work memory,1GiB PostgreSQL,2s ownership and
240s archive readback stay separate. The qualified Benchmark controller now uses this policy.

Recovery has mutually exclusive paths. After a migration attempt, it fences
and takes two complete inventories and preserves the database with the
candidate stopped; it cannot restart the old image. Before any migration
attempt, it can recheck full ACK/schema evidence and restore the exact prior
containers. Test each entire path against one480s deadline, targeting384s or
less. Separate path timings cannot prove a combined operation fits one clock.
Private maintenance rehearsal wall time must include its separate preparation,
core and cleanup/restoration phases and their outer supervisor deadline.

## Parallel ownership and order

- Core agent: controller/transition clocks, exact integer policy, stale policy
 refusal, one-use authority and failure-clock tests. Offline66 tests passed;
 the packaged controller stays within the existing size cap.
- CI session: matching preprod transport validation/tests and trusted-main
 discovery-workflow timeout (#303). No variable or host changes.
- Profiler agent: three bounded representative outbox buckets, native versus
 candidate query plans, byte counts and channel overhead. Root alone executes
 the reviewed read-only program, with no concurrent host probes.
- Qualification agent: a separate480s diagnostic and private rehearsal tools,
 strict same-frame full11/22 comparison, explicit deadline scopes and reserves.
- Root: independent review, consolidated#302 updates, exact source/integration
 CI, publication and all Benchmark operations. Another session independently
 reviews actual custody evidence and the budget patch.

## Gates before collection resumes

- [x] Preserve original failure and partial-result evidence; no blind restart.
- [x] Test native order, exact bytes, duplicate multiplicities and fallback.
- [x] Pass sourceCI46933213944 for the earlier0bf543a candidate. This does not
 qualify the later budget patch.
- [x] Finish bounded outbox profiling; reject the slower serializer and preserve
 the original native full-row hash. Report timing limits honestly.
- [x] Qualify the coordinated policy through exact source and full integrationCI.
 Merged push46936413149 passed all7 jobs; main controls#303 also merged.
- [x] Complete the read-only two-scan480s measurement:383.988544s, both
 inventories and all22 records match. Narrow384s target margin0.011456s;
 this is one current-size diagnostic, not actual recovery/restoration.
- [ ] Publish exact successor. Use the OLD controller to leave the old exact
 transition; never rewrite its journal to impersonate the new policy.
- [ ] On fresh generated container identities, qualify actual recovery paths,
 restoration, reserves and complete preservation before installing anything.
- [ ] Verify restricted controller identity, exact CD receipt and readiness.
 Refresh production OFF and archive-worker evidence before admitting collection.
- [ ] Resume the same B with a fresh fenced writer; record the real gap and
 first new saved receipt. Verify all3 feeds, dashboard and exact hosted readback.
- [ ] Observe renewal across rollovers and sustained collection beyond77min,
 with saved/ACK progress, backlog, source ages and explicit telemetry gaps.

GitHub has an active [Actions/Webhooks incident](https://www.githubstatus.com/incidents/121bhnw0ptrb).
The required merge-candidate status is missing after one normal reopen. Keep
the gate; do not create a passing status or repeatedly retrigger a green SHA.

## Growth remains a separate milestone

Full-history hashing is linear. This finite budget does not qualify72-hour
rotation or indefinite retirement. Compact sorting is qualified only through
1.25M raw rows; other eligible counts use native ranges, with the existing
2,097,152-row admission bound. Representative distribution/growth and scalable
custody must be qualified before the long-window rollout. Dashboard queries,
archive readback and deterministic replay retain their own acceptance targets.

## Publication handoff at18:28UTC

#302 merged at0d22323f; exact source and merge CI passed. The main CI/CD
session owns#303 and GitHub evidence availability. Publication46938929656
stopped in prepare with no external package/tag/release step run. Its generic
hold is preserved; an empty canonical source-run lookup is separately observed.
Root owns Benchmark operations and must keep preprod0d pinned through accepted
publication and CD. Do not rerun source CI or retry publication without a new
verified evidence change. The actual release20 inputs do not yet exist.

Private recovery tools passed26 offline tests and independent review. PRE
is fresh at the rehearsal's point of fence. Installation verifies its exact
historical PRE through the successful durable rehearsal/snapshot/restoration
chain, and requires a later matching POST no more than900s old at intake and
immediately before mutation. This preserves original freshness semantics; it
does not extend900s or recycle a historical receipt as a current observation.

## Publication recovered at19:47UTC

Canonical listing now returns exact passing push46936413149. Fresh publication
[46955449059](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46955449059)
passed under main92f27718, publishing.20 source0d22323f. Archive SHA-256
`1a1cade414eca683922c9b6ba1e4e5e8896d8e352e9bd6133d4e79748eda5ac0`
and manifest`b3dd87aeba9679b5bb6cdd91d9bea000071cedb9b854331a33b3ce489387d13e`
match downloaded assets. All19 controller members match the tested bundle.
The exact publication-bound read-only capture passed at19:50:13UTC:
208.081s transport /206.705s native, complete11/22 equality and zero pending
for978936 watch outbox rows. Original physical identities match. Receipt
SHA-256`e74c1c97fbfcc13ad9d2d7d3d7346cab0e573271eb06c8d42358a5fcfa1b50c1`.
This is one preservation scan, not a two-pass recovery or restoration proof.
No leave, fence, restoration, controller install, CD or collector start occurred.

## Effective quota drift found before OFF

At19:55UTC preleave OFF guard refused before invoking the restricted OFF
command. Read-only diagnosis pins the failure to stock `_kernel` converting
`memory.swap.max`: it is`max`, while Docker Memory/MemorySwap both equal1GiB.
Same original PG container/PID/birth, memory.max1GiB, CPU1, host SwapTotal0
and actual swap.current0. The drift cause/time is unknown. Prior capture
checks Docker state and the named receipt but does not inspect this kernel
swap allowance. Do not interpret it as proof of collector memory pressure.

Keep original failed attempt and guard. Prepare one exact same-value Docker
quota reconciliation for current1GiB/B16, with same identities, global OFF,
zero pending, fresh complete custody proof, one-use attempt and literal kernel0
readback. No PostgreSQL recreation, new authority or memory-limit increase.
The older512MiB/epoch11 helper is inapplicable. Reconciliation has not run.

## Same-value reconciliation at20:07UTC — PASS

One reviewed Docker update reapplied Memory=MemorySwap=1073741824 to the
original PostgreSQL CID. Stock kernel verification now proves swap.max0,
swap.current0, same boot/PID8976/birth9304422/cgroup inode17275, RAM1GiB and
CPU1. All physical/journal/profile/intent/worker hashes stayed equal.
Actual operation3.510s, exactly one update; no restart, authority or data change.
The source programme and seven offline tests were independently reviewed.
The original failed OFF receipt is retained. A new full publication-bound
capture started after successful reconciliation; new maintenance chain and
actual recovery/restoration are still required before controller installation.

## Old-controller transition completed

Successor chain bound to actual reconciliation and post-fix capture3082e22e
completed each fixed phase: OFF, worker-before, worker-stop, worker-after,
sealed-status and leave. Actual leave gate PP_GENERATED_RESTORED returned
collector disabled, postgres_recreated=false, cloud_enabled=false and
retirement_enabled=false, with original600/300/930 policy. Four application
services returned to generated.17 mode. Exact leave result SHA-256
`8adf28e4d238530353173b61f706f689741ab751a0ab135f46b32ca4ef998cef`.
Generated full-preservation capture is running before real recovery rehearsal.

## Generated capture completed; cross-state comparison held

Actual generated observation e89bc00e9e2e6564725b3bdc298fb5e377859981a73addab147fec8a66195da5
completed in197.093s transport /196.145s native at20:17:26UTC. Capture
accepted=true means acquisition completed, not full cross-phase equality.
Comparison correctly refused: all22 catalog entries and9/11 inventory
entries match, and every retained outbox origin matches. Generated outbox
count21369 is unchanged but pending45 became0; generated archive21324 became
21369. No rehearsal was staged/launched.

Next independently qualify a read-only exact45-row bridge: identify actual
ACK/archive IDs in the transition bracket, verify canonical archived envelopes,
reconstruct original generated outbox digest with ONLY those ACKs projected
NULL, and original generated archive digest excluding ONLY those exact IDs.
Both must equal historical recorded digests, while current digests equal the
new capture and all other inventories remain equal. Counts alone are insufficient.
No blanket generated exception, ACK rollback or rewritten baseline is allowed.

## Exact generated-drain observation — PASS

Reviewed programme8b8cc837 ran read-only once; receipt b88b0d2f passed
20.216s transport. All45 saved canonical envelopes match; both reconstructed
PRE digests and both actual POST digests equal their historical/current
anchors exactly. Original kernel no-swap and physical service identities
verified before/after. No row exclusion beyond those exact reconstructed
ACKs, no SQL mutation, no admission/deletion/new-baseline authority. SQL
timestamps do not prove the authenticated actor; the controlled leave
receipts remain separate provenance.

[Sanitized observation](evidence/benchmark-generated-drain-bridge-2026-12-02.json).
A fresh full generated capture follows. Its full current inventory and22
catalog entries must match the original generated observation exactly; only
the historical LIVE-to-generated transition can use this exact bridge.
Remote recovery, PRE-to-POST and installation retain full strict equality.

## Actual two-case rehearsal launched

Fresh current generated receipt acd91afb58ec9cbc822ae12797658573e3ffd97cbe6b2f3ebff3852939bb8913
fully matched original generated inventory/catalog/physical roster. Its
900s admission window ends20:49:17UTC. The exact bridge SHA is carried in
PRE and checked by unchanged stock result/installer validators.

Reviewed programme cd60bab9bb8b2a2657f3544849e7785ace331c1444f48edeefe8412b26ba2440
was staged and launched once. Preparation240s, fenced-core480s and independent
stock pre-DDL restoration480s retain separate clocks; each actual case must
finish≤384s. The outer1350s unit is not a combined480s acceptance claim.
At20:40UTC preparation snapshot and fence-start markers exist; no restoration
or final result yet. No candidate installation/CD/ON authority is established.

## Real recovery and restoration passed

Durable remote result b7fc99f7d0041567e5223c26b1bb3cea6bd6e5f851ce81fccce6c18b80e7a174
passed the unchanged published result checker and independent review.
Preparation137.787318s/240; fenced-inventory317.771070s/480, below384 by
66.228930s; separate stock pre-DDL restoration143.191902s/480, below384 by
240.808098s. Combined serial rehearsal598.757272s is not one480s case.
Both complete inventory maps equal current PRE and each other, protected
22-generation catalog and15 origin ACK state remain bound. Original four
container IDs and PostgreSQL retained. OOM delta0 and swap0 in recorded
intervals; bulk-scan I/O/memory pressure does not identify an earlier feed failure.

[Sanitized actual receipt](evidence/benchmark-real-recovery-rehearsal-2026-12-02.json).
Fresh post-restoration capture is running. Installation still requires strict
full11/22 POST equality, original4 CIDs with new processes, current PG, fresh
POST≤900 and exact durable snapshot/result lineage. No controller installation,
CD, collector ON or72-hour acceptance is implied.

## Successful second POST, installation and identity

Original POST command exited remotely2; the local wrapper failed to save
its response. Cause is unobserved. Both that claim and forensic failure
record9621c4da are immutable. The separately recorded second read produced
actual accepted POST41c8e7f784815c004bb494d108cd23cf1283177d7ae0c20d7c71b1dd4bfd3dd3
at20:56:11UTC;189.935s transport. Stock qualifier verified full11/22 equality,
same original PG8976, same four app CIDs with new PIDs/starts and restart0.
The installer explicitly pins both attempts and uses only this positive
second capture; no relabeling or arbitrary replacement input is accepted.

Reviewed installer8a075b4c staged/launched once and durable resultc6122265
passed. Existing forced-key restricted identity independently passedfe809afa,
proving installed20760890 and1200/480/1710. Benchmark environment controller
pin read back20760890; no production setting changed.

Normal CD46970126418 for exact.20/source0d22323 passed hosted preflight and
queued private deploy143782334300. One normal generated-only permit is armed,
expiry21:38UTC. Fresh verified runner is prepared but not yet registered.
No new application acceptance or collector ON is implied.
