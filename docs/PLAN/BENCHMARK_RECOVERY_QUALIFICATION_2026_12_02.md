# Benchmark recovery qualification — December 2, 2026

Entry point: [master checkpoint](INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth).
Live progress: [milestones](../MILESTONES.md).

## Current state

Release `.20` is deployed on exact source `0d22323f`; normal CD
46970126418, native READY_OFF, scoped hosted authentication and proof rebind
passed. The structured worker is running. Supported watch admission restored
collection on the same B at epoch 17; three fresh feeds are visible and new
canonical records from all three sources match hosted readback exactly.
The initial78m6.962s baseline-to-final acceptance passed with the same session,
72 sampled lease advances and109,353 new verified ACKs (23.27 records/s).
At23:37UTC collection remains ON. The earlier~7h26 failure horizon and
representative growth/72-hour acceptance remain open.
[Final evidence and observation limits](evidence/benchmark-20-sustained-acceptance-2026-12-02.json).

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

| Clock | Previous Benchmark | Installed Benchmark .20 |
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

## Recovery and live-acceptance gates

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
- [x] Publish exact successor .20 via 46955449059; old controller completed
 the old transition's normal leave without rewriting its journal.
- [x] Qualify real current-size recovery: core 317.771s and separate pre-DDL
 restoration 143.192s, each under 384s targets and 480s hard clocks; preparation
 137.787s and serial total 598.757s remain separate measurements.
- [x] Verify restricted controller identity, normal CD 46970126418 and READY_OFF;
 authenticate existing scoped archive roles, refresh only source/image proof,
 verify worker readiness and fresh production OFF before admission.
- [x] Resume the same B at epoch 17 with a new fenced writer; all three feeds,
 dashboard and exact hosted revisions are verified. Retained A remains sealed.
- [x] Bound last/first matching saved events for all three feeds around cutoff
 1,305,982. Polymarket receipt gap: 15:09:47.553491→22:02:20.844359 UTC
 (6h52m33.291s). That gap remains missing, not backfilled. First new quote
 outbox creation was 22:02:20.940619 and verified ACK 22:02:26.715265;
 commit completion and first API/browser visibility are separate measurements.
 [Anchored records and query limits](evidence/benchmark-20-restart-source-anchors-2026-12-02.json).
- [x] Initial78m6.962s same-session acceptance completed23:21UTC;73 periodic
 samples span71m18.68s with separate checks during the initial408.28s gap.
 Saved/ACK progress, five boundary observations, source ages and backlog recorded.
- [x] Focused available logs22:02→23:37UTC completed without truncation:
 three writer_lock/db_lock_unavailable refusals,20 TimeoutError plus2
 watch_renewal_unavailable observations,21 unavailable→running transitions.
 No per-request HTTP409 pairing or attribution of historical.17 failure.
- [ ] Longer horizon, representative growth/recovery and72-hour retirement.

Earlier publication attempts were held by missing GitHub merge/source status
and recorded an [Actions/Webhooks incident](https://www.githubstatus.com/incidents/121bhnw0ptrb).
The exact source listing, publication and normal deployment subsequently passed.
The historical missing-status hold is preserved below; it is not the current
release state. No release gate was bypassed.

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

## Historical December 2 recovery checkpoints

Relocated verbatim from the master entry point. These notes preserve their
original observation times and tense; follow the current state above for work
order. They grant no new operational authority.

**22:12 UTC — Exact visible-to-archive match: PASS.** Three fixed event IDs
from the ordinary Market DOM resolve through indexed local keys and match
immutable Supabase revisions. Polymarket market 3149401, slug, bid 0.82,
ask 0.83 and sizes 1484.7800/128.0000 match the displayed quote exactly.
Coinbase uses its actual `core.current_prices` archive revision; Robinhood
and Polymarket use protected evidence. Coinbase/Robinhood screen evidence
contains IDs only. This does not establish the earliest rollover quote or a
monotonic receipt-to-screen latency. Grafana shows live ACK/lag and SQL graphs;
Supabase scrape-health chart is 1. A five-second resource sample found about
2.66 GiB available host RAM, zero OOM/swap and API/operator CPU throttling.
Keep quotas unchanged during sustained qualification; the sample does not
attribute a collection delay. Read-only status sampling is running through
23:21 UTC; record earlier observation gaps separately.
[Exact event evidence](evidence/benchmark-20-visible-archive-match-2026-12-02.json) ·
[Resource sample](evidence/benchmark-20-initial-resource-sample-2026-12-02.json).


**22:05 UTC — Collection restored; initial live checks PASS.** Existing scoped
Supabase writer and reader both authenticated on `.20`; canonical historical
readback matched, then only the root proof's source/image metadata changed.
Structured worker is healthy and raw retirement remains OFF. Supported watch
admission obtained epoch 17 on the same B, with a valid renewing session.
The visible dashboard showed all three fresh feeds. Independently authenticated
hosted readback matched new Coinbase, Robinhood and Polymarket WebSocket
records byte-for-byte. Between cached archive observations 195.470s apart,
B gained 4,602 verified ACKs (23.54/s); pending fell 52→40 and oldest pending
age 2.476→1.905s. A stayed sealed with zero pending. These are initial samples,
not continuous-run, earliest-quote latency or 72-hour acceptance. Continue
same-session renewal, rollover and backlog observations beyond 77 minutes.
[Initial live evidence](evidence/benchmark-20-initial-live-2026-12-02.json).


**21:47 UTC — .20 deployed; READY_OFF verified.** Normal Benchmark CD
46970126418 passed on exact source `0d22323f`, with image `dfe479d6` and
controller `20760890`. The ephemeral runner completed and deregistered.
Native ENTER preserved current B, epoch 16, its original start time and sealed
A. Collection remains OFF while existing scoped Supabase credentials are
verified against the new image and the source-bound archive proof is refreshed.
The read-only READY_OFF capture matched all 22 generation catalog entries and
all 14 non-generated outbox origin maps, including 978,936 watch records and
zero pending. It recorded ten global inventory differences across authorized
generated CD work; this is scoped preservation evidence, not full global
inventory equality or deletion authority. Next: archive worker readiness,
fresh production-OFF proof, supported watch admission, then live three-feed,
dashboard and exact hosted ACK checks. No raw retirement or 72-hour capacity
acceptance yet.


**Controller installed and identity verified.** New20760890 controller
passed durable install and restricted-key identity checks with1200/480/1710
policy. The second POST capture41c8e7f7 matched all11/22 and same original
PG; all four application containers have new restored processes. The first
POST command refused and its error response was lost by the local wrapper;
its cause remains unknown and its separate failed attempt is preserved.
No failed capture was substituted for the successful second observation.
Benchmark environment controller pin now matches20760890. Normal.20 CD
46970126418 preflight passed and private deploy is queued. Collector remains
OFF; application release/live acceptance are not yet complete.

**Actual recovery rehearsal: PASS.** Complete fenced-inventory recovery
317.771s and stock pre-DDL restoration143.192s both cleared384s targets and
480s hard clocks. Preparation137.787s; serial rehearsal total598.757s.
Both full inventories match current PRE and each other;22 generations and
15 origins remain bound, watch978936 rows/zero pending. Original PostgreSQL
and four application containers preserved. Fresh POST is running to verify
restarted processes/full custody before installation. No new controller/CD/ON
yet; this is current-size maintenance proof with collection OFF, not72h capacity.
[Actual rehearsal evidence](evidence/benchmark-real-recovery-rehearsal-2026-12-02.json).

**Actual rehearsal ACTIVE,20:40UTC.** Fresh full generated captureacd91afb
matched all11 current inventories,22 catalog entries and original five service
identities after the exact drain proof. Reviewed programmecd60bab9 staged and
launched once; preparation snapshot and fence-start markers exist. No result
or restoration receipt yet. Applications may be fenced; collector remains OFF.
Do not run concurrent Benchmark queries/deployments or install the controller.
Both actual480s cases must independently clear384s, followed by fresh POST,
verified installation, accepted CD and live acceptance. Sourcepreprod0d stays pinned.

**Exact generated-drain proof: PASS.** A20.216s read-only observation
verified all45 canonical envelopes and reconstructed both historical full
generated digests exactly, while current digests match the new capture.
All retained origins/catalog remain equal; no row was ignored or rewritten.
Stock kernel no-swap and original service identities verified before/after.
A fresh full generated capture is running before rehearsal; staging remains
pending its qualified current PRE and an exact receipt-bound compiler.
[Measured custody bridge](evidence/benchmark-generated-drain-bridge-2026-12-02.json).

**Generated comparison: HOLD.** The197.093s capture completed, but full
comparison correctly refused. Same PostgreSQL and all22 catalog records match;
9/11 inventories and every retained outbox origin match. Generated outbox
count stays21369 while pending45 becomes0, and generated archive grows
21324 to21369. This is consistent with normal generated-worker drain during
leave, not yet proof of the exact change. Verify all45 IDs/envelopes and
reconstruct BOTH original full generated digests in a read-only snapshot.
Do not ignore generated rows, rewrite receipts or stage the rehearsal before
that custody bridge is independently qualified. Collection remains OFF.

**Maintenance transition: PASS.** Installed old controller completed normal
OFF, structured-worker stop/status, sealed-archive OFF status and exact old
leave. Generated.17 application services are restored; PostgreSQL was not
recreated. Collection remains OFF and the dashboard is in generated test mode,
not a live-feed acceptance. Fresh generated full-preservation capture is running.
Actual recovery/restoration qualification and new controller installation/CD
remain pending. The original failed preflight and quota correction are retained.

**Quota reconciliation20:07UTC: PASS.** One reviewed same-value Docker
update restored actual kernel swap allowance0 on original PostgreSQL PID8976
and cgroup. RAM remains1GiB and CPU1; all application/worker identities,
held intent and global writer-OFF state match. No container restarted.
The original refused OFF attempt remains immutable. A fresh publication-bound
full capture is running after this correction; maintenance must use a distinct
reviewed successor chain, then actual recovery/restoration and accepted CD.
This correction does not establish the cause of earlier renewal409.

**Maintenance checkpoint19:58UTC:** the reviewed preleave guard refused
before sending OFF. PostgreSQL retains the same container/PID and Docker
Memory/MemorySwap=1GiB, but actual Linux memory.swap.max is`max` rather than
the required0. Swap use and host swap total are both0. This is effective
resource-policy drift, not observed swapping or attribution for the renewal409.
Preserve the failed attempt; qualify one same-value Docker quota reconciliation
and verify literal kernel0 before any new maintenance attempt. No OFF, leave,
restart, install or data change occurred. Do not relax the guard or reuse the
older512MiB/epoch11 reconciliation helper against current1GiB/B16.

**Publication checkpoint19:47UTC:** canonical source-run listing recovered,
#303 merged at92f27718, and fresh create-only publication46955449059 passed.
Release`v0.2.0-pp.benchmark.20` binds source0d22323f and CI46936413149.
Downloaded checksums, archive and all19 controller members match the tested
20760890 bundle. The publication-bound read-only preservation check passed at19:50UTC in
208.081s transport /206.705s native. All11 inventories and22 catalog entries
match, including978936 watch outbox rows and zero pending. No host policy,
application or data mutation occurred. Actual
recovery/restoration qualification and accepted CD remain before collection ON.
The18:28 hold below is historical, not the current publication state.

**Release checkpoint18:28UTC:**#302 merged normally at0d22323f after source
and full merge-integration CI passed. Exact merged pushCI46936413149 also
passed all7 jobs; all11 mandatory native metadata cases ran with zero skips.
Candidate.20 publication46938929656 stopped in prepare; package upload, tag
and release steps were skipped. Its log reports a generic required-check
hold. The canonical Actions listing still returns no source run for0d22323f
despite direct run/check evidence of success. Keep the release gate; do not
rerun source CI, manufacture a status or retry publication without new evidence.
Main CI/CD controls#303 remain with the CI session. The tested private v5
packet is ready but locked pending actual publication. No host has changed.

**Latest measurement18:01UTC:** final native-outbox candidate completed two
full inventories and all22 catalog records in383.988544s under the proposed
480s diagnostic clock. Both matched the earlier exact digest. The384s target
was met by only0.011456s; one run is not repeatability or growth headroom.
Final source92f6f45 passed all7 CI jobs in46934751657, including all11 native
metadata tests with zero skips. Actual fencing/recovery and restoration still
require separate qualification. No installed policy, collector or data changed.
The experimental0216 provenance remains recorded; its complete tree and19
bundle members equal92f6f45. New normal-deployment hashing projections from
these native passes are655–687s before other work. Required integration is
still absent during GitHub's incident; release adoption remains blocked.

**Current state: collection OFF; no new deployment or deletion.** The existing
.17 collector stopped at15:09:57UTC after a renewal409 held its supervisor and
the lease expired. The separate .18 dashboard API and PostgreSQL stayed running.
Successful collection for hours did not qualify deployment recovery at the larger
retained-data size. Earlier claims that all bugs were fixed were too broad.

The renewal retry and private fixed-label diagnostics merged in#298, source
1c0e1dea, with exact CI46917359539 PASS. Candidate.19 published in46918773610
but is **not deployed**. Its current-size preservation preflight found a second
issue: the stock raw.events fingerprint sort returned SQLSTATE53400 at its first
FETCH (13.601s), exceeding the unchanged64MiB temporary-file guard. Seven earlier
core-table checks passed. This is a query workspace limit, not proof of a full
SSD, an OOM, or the cause of the earlier renewal409.

[Measured failure and offline repair](evidence/benchmark-raw-inventory-sort-2026-12-02.json).

**Measured combined result,17:30UTC: HOLD.** The first complete eleven-table
inventory matched the previous exact digest in166.452s (raw25.994s, full
outbox136.225s). The second raw scan completed26.692s, but its outbox scan
reached the existing deadline. The22-generation post-catalog and restoration
were not reached. Local outbox fixture gains did not carry over: the real
outbox phase was only2.81% shorter across single passes; this is not a causal
speedup proof. Do not deploy from this partial result.
A bounded3-page actual profile then showed the proposed outbox serializer
slower on all three sampled pages, with identical hashes. It is excluded from
the release; retain the original native full-row serializer. The raw-sort fix
and coordinated budget candidate remain.
[Outbox profile](evidence/benchmark-outbox-page-profile-2026-12-02.json).
Exact combined sourceCI46933213944 passed all7jobs for0bf543a1. GitHub still
has not reported the required merge-candidate integration check after one
normal reopen; the check remains required. Current work is a bounded outbox
profile and a coherent recovery-budget proposal, with no live limit change.
[Detailed plan and ownership](BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md).
[GitHub’s active Actions/Webhooks incident](https://www.githubstatus.com/incidents/121bhnw0ptrb),
reported16:26UTC and updated17:02UTC, says workflows may be delayed or fail
to start. This is consistent with the missing integration event; it does not
prove the cause of this specific run. Preserve checks while GitHub mitigates.

- [x] Preserve old A/B, all20 historical generations, failure evidence and the
  existing ownership, readback and resource guards. No new authority to delete.
- [x] Fix CI evidence creation before checkout;#299 merged to trusted main.
  Real CI Preprod46915410079 uploaded a valid PASS report whose artifact digest
  was independently verified. The Node punycode warning did not cause failure.
- [x] Remove displayed server IPs from main and preprod documentation in#300
  and#301. Deployment bindings, AWS access rules and history were not rewritten.
- [x] Reproduce the raw sort failure with1,050,000 generated rows on actualPG17.
  The bounded native-range candidate returned every row and the exact reference
  digest in10.395s under the same19s/64MiB/2MiB limits. Numeric ICU collation,
  duplicates, one snapshot and the1024-row fold also passed:7 native tests and
  12 existing resource tests. Fixture timing is not a Benchmark performance claim.
- [x] Run one complete read-only ranged-candidate inventory on Benchmark:
  all11 tables and22 generation catalog entries passed in237.260s. Raw metadata
  took54.696s; full outbox payload/ACK hashing took140.163s. Two complete scans
  cannot fit300s at that rate, so no cutover was attempted.
- [x] Test byte-equivalent outbox serialization and compact raw hash sorting
  locally. Outbox hashing improved29.6% on its fixture. Native1.25M-row raw
  sorting improved20.708s to7.384s, preserving the exact digest; an incompatible
  native collation fell back safely. Corrected candidate passed11 mandatory
  native tests with zero skips, including both million-row algorithms and
  malformed-result refusal. These are not combined VM timings.
- [ ] Pass combined candidate source/integration CI, measure both complete
  inventory scans and restoration with reserve under the unchanged300s limit,
  then publish and adopt the exact accepted successor to.19. Preserve all
  payload/ACK checks, duplicate counts, native ordering and original digests.
  Use the supported OFF/generated transition on its fresh generated frame.
- [ ] Refresh production OFF and archive-worker readiness before admission.
  Resume the same B with a fresh fenced writer; preserve A and every retained
  generation. Record actual collection gap and first new receipt.
- [ ] Verify Polymarket, Coinbase and Robinhood freshness, PostgreSQL persistence
  and authenticated Supabase readback; inspect the Market decision fields and
  dashboard API/browser timing. Report ON only from fresh accepted evidence.

**Prevent recurrence:** keep the million-row regression in mandatory native CI;
warn on fresh observed lease headroom before expiry; distinguish stale telemetry
from a real renewal confirmation. Surface inventory last-success age, duration
and table-size headroom using preflight receipts, not periodic heavy sorts.
Test transient409 recovery, persistent refusal, explicit OFF and source pauses.
Run representative-size read-only deployment preflight before a cutover, then
sustained collection while measuring feed ages, ACKs, backlog and CPU/memory.
The alarm is notification; it does not authorize ON or override an integrity hold.

The existing2,097,152-row metadata admission bound remains. This repair does not
qualify72-hour rotation or indefinite retirement. Scalable custody/retention and
representative growth tests remain later checkpoints; do not infer them from a
short run or a single successful release.

<!-- End of relocated historical checkpoints. -->
