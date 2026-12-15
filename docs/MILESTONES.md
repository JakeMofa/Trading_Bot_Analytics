## December 15 — Benchmark lock recovery and adoption

- [x] Reproduced producer admission/writer-SHARE convoy on disposable PG17;
  original ordering failed the two new tests, corrected ordering passed both.
- [x] Independent root rerun: two new native tests and six existing ownership,
  OFF/transfer/isolation tests passed without skips. Independent lock-order
  review found no inverse lock cycle introduced.
- [x] Optional archive timing regression suite passes, including unavailable and
  corrupt readback: original retry/hold survives and neither failure ACKs data.
- [x] PR #310 exact source CI49606975247 attempt2 and required merge check
  passed; merged atffbf98863f2b. All321 native application tests passed on the
  first attempt, but its180.268s exceeded180s; one unchanged retry passed.
- [ ] Complete preservation baseline and Benchmark deployment. Actual stock
  raw digest failed at FETCH with1,968,158rows;19s/480s limits unchanged.
  [Current diagnostic evidence](PLAN/evidence/benchmark-lock-recovery-2026-12-15.json).
- [x] Bound large raw binary sorts with native collation witnesses.30 native
  metadata tests (zero skips) and4 bundle tests pass; unchanged expanded cap.
- [ ] Runtime qualification: one raw pass96.426s, but full-inventory/repeat scans
  still hit19s. Near1GiB PG cgroup with2.6GiB host headroom and9.38GB physical
  rereads suggests cache pressure. AWS burst99.5%; noOOM or swap. No adoption.
- [x] Reversible2.5GiB raw diagnostic passed in81.910s with identical digest
  and1,968,158rows; disk reads3.81GB, zero new memory-max events/OOM/swap.
  Same PG process and original1GiB restored safely. Exact-scope no-swap policy
  repaired beforehand. Complete inventory/profile/recovery remain unqualified.
- [x] Implement exact Benchmark-only2.5GiB receipt/derived-overlay support;
 33 memory/profile/Compose tests pass.512MiB/1GiB paths and other services
 remain unchanged. Expanded package294,727≤294,912bytes. Not installed/adopted.
- [ ] Restore and verify all three live sources plus authenticated hosted ACKs.
- [x] Implement bounded outbox manifests: two narrow4096-row primary-key
 passes share the original read snapshot, validate all origins before hashing,
 and retain the exact native payload/ACK page digests. No global descriptor
 list. Six protocol and five owned PG17 cases pass; independent26,456-row
 parity in three time zones, late-origin refusal and concurrent snapshot pass.
 Real retained-volume qualification remains pending. Expanded package298,615
 bytes fits the reviewed292KiB finite cap; compressed256KiB bound unchanged.
- [x] Actual combined11-table inventory passed312.973s; outbox226.976s over
 2,166,680rows, watch1,840,513/zero pending, exact raw digest. Both narrow
 passes saw the same rows; max manifest header0.460s and hash request1.361s.
 Safe1GiB restoration, zeroOOM; no collector authority or paired recovery proof.
- [x] Old207 normal LEAVE returned PP_GENERATED_RESTORED, collector/cloud/
 retirementOFF and PostgreSQL not recreated. Exact old journal hash captured.
- [ ] Qualify Benchmark-only900s recovery at720s target, then install/deploy.
 Measured two-scan projection625.945s excludes fence/anchor/restoration.
 Coordinated1800work/2730transport/48min job retains150s overhead; legacy
 600/180 and SQL/lease guards unchanged. Actual paired rehearsal still pending.
- [x] Prepare named100-row Benchmark-watch opt-in with root-owned profile and
 exact environment checks. Default50 and256KiB/readback/ACK guards unchanged.
 Five profile and six backend/native integrity cases pass;465 foundation cases
 discovered,25 agent/33 root native-environment skips, no failures. Final
 package299,690bytes fits296KiB. No activation or live throughput claim yet.
- [ ] Prove archive throughput and backlog recovery while collecting; 72-hour
  swaps/retirement remain disabled. Preserve old A/B and all retained history.

The installed `.20` was OFF at epoch18 in the fresh inspection. Earlier merged
fixes were not installed; generated/native successes do not establish live
recovery. See the [active workstream](PLAN/BENCHMARK_LOCK_RECOVERY_2026_12_15.md).

## December2 — Archive pressure, source recovery and preventive fixes

- [x] PR306 passed exact CI47042095571/required checks and merged at61c079bc.
 Generated retirement/replay passes; no new runtime image deployed.
- [x] Actual sampled backlog peaked9,743;400-page worker tail completed29.78ACK/s
 with no retry/hold. Do not call this a proved >10,000-worker failure.
- [x] Record05:41UTC source holds: PM ExceptionGroup and CB write_rejected;
 generic old logs do not prove a precise pre-write capacity cause.
- [x] Recover held readers using existing per-feed controls after queue drained.
 Same global epoch17/actor/B and operator process; no deployment/globalON/OFF.
 Input gaps remain; Polymarket display counters restart separately from durable ACKs.
- [x] At05:51:42UTC, three sources writing;1,320,128ACK/516pending/oldest11.77s.
 Coinbase provider40.16s vsreceipt1.51s remains unresolved freshness evidence.
- [x] Typed pre-write watch pressure retry and bounded over-cap drain implemented,
 preserving admission/write/renewal10,000 cap and all integrity/deadline fences.
 Root7/7 native8.227s and7/7 restricted shared4.605s, zero skips; teardown exact.
 Independent peer reviews passed. Unknown/mixed/fatal writes remain held.
- [x] Repeat supported per-feed recovery at06:16UTC after old-image source holds;
 global epoch17/session preserved. This is temporary manual recovery.
- [x] Diagnose initial PR307 CI:318/319 native passed; one literal index-name
 assertion failed. Qualify actual native index properties, retain bounded scan
 checks and add buffer/no-temp-I/O limits and diagnostics. Runtime unchanged.
- [x] Exact PR #307 source `8bf7233` passed all seven CI jobs in run
  47049765832 and all required merge checks. Merged 06:38:26 UTC at `ffba9aee`.
- [ ] Install the merged fix and repeat the live continuity and backlog test.
  At 06:38:09 UTC, `.20` still owned B/epoch 17 with a valid lease, but PM/CB
  receipts were 241s/243s old while Robinhood’s was 0.59s old. The latest B
  sample showed 1,405,563 ACKs and 2,546 pending. Manual recovery was temporary.
- [x] Supabase applied 64 GB around 06:33 UTC, with Micro compute, 3,000 IOPS
  and 125 MiB/s unchanged. SQL reported `default_transaction_read_only=off`
  and 8,677,250,739 database bytes. The disk increment is $6.50/month vs. 12 GB,
  or $7/month above the included 8 GB. Spend cap disabled.
- [x] Third supported per-feed recovery at 06:39 UTC. At 06:41:50 UTC, all
  three sources had recent local receipts; Coinbase provider age was 15.29s.
  Same B/epoch 17, 1,412,510 ACKs and 1,105 pending.
- [x] Completed all six authorized hosted Storage phases. The same original
  version ID, 98 bytes and SHA-256 matched after V2 and after the current
  delete marker. Catalog metadata independently confirmed the marker.
- [x] Revoked synthetic access, removed two test permits, retained four deny
  fences, signed out and banned both identities. Both returned `user_banned`
  and had zero sessions. V1, V2 and the marker remain. [Hosted evidence](PLAN/evidence/hosted-storage-cycle01-2026-12-02.json).
- [ ] Qualify actual raw/structured retirement, post-removal replay and
  72-hour capacity.

- [x] Reproduce a pathological empty NULL-group plan in isolation; qualify an
  existing-index reverse witness at 15 buffers, without a planner hint or GUC change.
  Seven restricted native tests passed in 4.453s with full cleanup parity.
- [x] The bounded NULL-probe correction passed all seven source CI jobs at
  `ae7dbea75297adf70e093edc7a0fcb22c4435eb0` and the required Verified merge
  candidate check. PR #308 merged at 07:12:23 UTC on December 3 as
  `ff4569e6badfa9b2adb8481c5522eee60e2d05d5`. Benchmark still runs `.20`.
  [CI run 47054801025](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/47054801025) · [PR #308](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/308).

- [x] Measure ten tiny read-only queries from the worker container: median
  54.09ms, maximum 108.68ms; separate fresh connection checkout 581ms.
  Existing worker connection reuse remains on. This is not full-page timing.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--archive-backlog-and-source-recovery).

## December 2 — Renewal retry across ownership transfer

- [x] Added one native regression using real PostgreSQL, authenticated ASGI requests and two actual watch ticks: first renewal returns 409, ownership moves to a successor UUID/epoch, then the displaced collector's retry is refused.
- [x] Stale cleanup preserves the successor's enabled flag, UUID, epoch, generation and exact lease deadline; no new ON permit or session start occurs.
- [x] Eight focused tests passed with zero skips in 3.647s in the integration worktree; independent exported-source run passed eight with zero skips in 3.704s.
- [x] Test-only change; no runtime, live host, quota or deployment change.

## December 2 — Exact displayed-event archive proof

- [x] Three DOM event IDs match indexed local immutable revisions and authenticated hosted readback.
- [x] Polymarket market/slug, bid/ask and quantities match the visible quote exactly; reference cards match IDs only.
- [x] Native PostgreSQL fixture validates six index lookups, real per-source record types and typed provenance; malformed/no-ACK fixtures are rejected.
- [x] Grafana live ACK/lag and SQL charts are updating; Supabase scrape-health chart is 1.
- [x] Five-second resource baseline preserved: approximately 2.66 GiB host RAM available, no OOM/swap; API/operator CPU throttling remains observed, without causal attribution.
- [ ] Same-session sustained renewal and market rollovers remain under observation; earliest-quote end-to-end timing is not established by this sampled match.

## December 2 — Benchmark .20 initial live recovery passed

- [x] Existing scoped Supabase logins and canonical readback pass on .20; source/image proof CAS verified.
- [x] Structured worker healthy; production independently verified OFF; supported watch admission starts same B at epoch 17.
- [x] Same session remains enabled with advancing lease; all three fresh feeds visible on the dashboard.
- [x] New Coinbase, Robinhood and Polymarket WS canonical records match authenticated hosted readback exactly.
- [x] Initial 195.470s archive interval: 4,602 ACKs, 23.54/s; pending 52→40, oldest age 2.476→1.905s. This is a sampled interval.
- [ ] Exact visible quote-to-hosted match, sustained renewal beyond 77 minutes and market rollover evidence.
- [ ] Representative growth/recovery and 72-hour rotation remain unqualified. Sealed A and historical generations retained; raw retirement OFF.

## December 2 — Benchmark .20 deployed and READY_OFF

- [x] Exact source CI and normal CD 46970126418 passed; ephemeral runner removed.
- [x] Native ENTER and read-only custody capture preserve A/B, all 22 catalog entries and 14 non-generated outbox origin maps; watch 978,936 records, zero pending.
- [x] Record ten global inventory differences across authorized generated CD work without claiming global equality or deletion authority.
- [ ] Authenticate existing Supabase roles on .20, refresh source/image proof and verify structured worker readiness.
- [ ] Fresh production-OFF proof, supported collector admission, then fresh three-feed/dashboard/hosted ACK and sustained renewal evidence.
- [ ] 72-hour capacity and rotation acceptance remain separate; no raw retirement.

## December 2 — Release unused hidden dashboard streams

- [x] Implement frontend-only visibility disconnect/reconnect and reject queued
  messages from a replaced EventSource; visible delivery cadence unchanged.
- [x] Root passes both real Chromium cases, 9.091 s/zero skips, and 14 release
  package tests. CI requires both cases and rejects skips/missing Chromium.
- [x] Generated one/three-viewer comparison models ~0.01479 cores saved by
  releasing two hidden streams; not a live CPU or whole-burst fix.
- [x] Fresh .17 watch status at 09:17:44 UTC still ON after 2h16m43s,
  same B/owner, 177,607 verified ACKs/19 pending/oldest1.061s.
- [ ] Pass exact source CI/review and merge the UI update.
- [ ] Qualify API-only adoption and verify actual collector continuity and UI.
- [ ] Complete generated Linux .25/.5 three-source burst comparison and measure
  steady whole-VM CPU/credit use before selecting resource changes.

## December 2 — Burst containment: inactive archive experiment and AWS baseline

- [x] Merge sustained .17 checkpoint and generated-clock fixture correction in
  #290 (`7d6e4fd`), full exact source/merge checks passed; post-merge CI passed.
- [x] Independently verify current operator remains .25 CPU at 08:41:57 UTC.
- [x] Read AWS hardware (2 vCPU/4 GiB/80 GiB) and CPU/burst metrics: credits
  99.599%→91.034% at 07:00–08:45 UTC; not exhausted, but sustainable-CPU
  qualification remains necessary before 72 hours.
- [x] Implement an inactive exact-watch 100-row option, preserving other 50/25
  paths and all byte/request/time/verification/ownership limits. No overlay enables it.
- [x] Root passes 51 focused tests/zero skips including real local PG17 retry,
  mutable revisions and independent 101-record verification. CI can skip the
  native fixture when PG17 binaries are absent; manual proof is recorded separately.
- [x] Characterize 1,200 identical synthetic rows on two local databases:
  25→17 pages; ~2.4% elapsed gain, worse per-page p95. No WAN/live win claimed.
- [x] Full source CI and independent final review passed; inactive option merged
  in #292 (`1a93edd`). It remains disabled on the live worker.
- [ ] Profile collector per-event work and competing API work. Feed connection
  reuse is already deployed; preserve the shared six-plus-two app connection budget.
- [ ] Qualify CPU .25/.5 and any archive activation with matched workload,
  stable ownership and backlog/freshness/credit measurements. No live quota,
  worker image or instance purchase has been made from these offline results.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--benchmark-17-collecting-live-acceptance-in-progress).

## December 2 — Benchmark .17 live acceptance

- [x] Merge recovery, ownership controls and test-only evidence; qualify exact
  source `d5e188f` and deploy .17 through CD Benchmark `46820820237`.
- [x] Test actual 300 s recovery: independent full inventories 150.552 s;
  separate stock restoration 56.836 s. No reduction in integrity checks.
- [x] Preserve the same PostgreSQL process/volume at 1 GiB and all 20 retained
  generations plus old current A before admission. Retirement remains OFF.
- [x] Verify scoped hosted roles and exact-image archive proof, refresh production
  OFF, start structured sync and collector at 07:01:00.596 UTC; restore original
  production SSH rules afterward.
- [x] Confirm live B, valid ownership and three fresh records matching Supabase
  byte for byte (Coinbase, Robinhood, Polymarket WebSocket).
- [x] Visually confirm all three BTC cards, current book, countdown and predictions
  on the live dashboard at 07:09:51 UTC, without an A/B selector.
- [x] Read identical pinned 500 local-A BTC reference rows while B collects:
  1.373 / 3.161 s including verification, 547,007 bytes, baseline-identical.
  SQL/API/tunnel time is combined; no hosted RPC benefit measured.
- [x] Complete 10-minute/121-sample resource observation: minimum 2675.49 MiB
  available, no swap/OOM, same PG/operator/API processes; ACKs succeeded during
  measured CPU quota pressure. No historical-cause claim or quota change.
- [x] Reproduce a generated-fixture clock race: expiry between calculation and
  forecast correctly returns no prediction. Capture one time per repeated
  storage iteration and retain an expiry/no-save regression; all 3 focused
  tests pass on disposable PostgreSQL 17. Exact CI's failed iteration was not
  timestamped, so reproduction is not proof of that run's cause.
- [x] Pass exact source CI for the fixture correction (`46832064024`) and
  combined infrastructure revision (`46833022159`). No live redeployment.
- [x] Still ON/running at authenticated 08:19:36 UTC, 78m36s after ON: 68
  sampled statuses, 15 native owner checks, same B/owner. 103,269 verified
  ACKs / 31 pending / oldest 1.737 s; collection left ON. This is not 72h proof.
- [x] Reprove post-threshold freshness at 08:22:09 UTC (81m09s): one new
  WebSocket envelope matches all 9,949 local/hosted bytes, receipt-to-ACK 2.675 s;
  collector remains enabled with same owner and renewed lease.
- [x] Record recovered burst (peak 1,951 pending / oldest 58.737 s) and
  Coinbase provider age up to 44.808 s. Late resource sample through 08:20
  finds no swap/OOM; collector saturated its .25 CPU quota during the burst.
- [ ] Qualify collector CPU headroom and inactive exact-watch archive 50/100-row
  batching under unchanged byte/integrity/ACK limits; no live quota/image change.
- [ ] Recheck Grafana panels after the blocking trial-plan notice is resolved;
  no billing changes made and no current-panel verification claimed.

- [ ] Before B reaches 72h, qualify complete archive readback, cold normalized
  history/prediction replay and remaining-ledger disk retention. With raw
  retirement OFF and old watch A occupied, the next switch safely stops with
  `other_slot_not_retired`; indefinite rotation is not accepted.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--benchmark-17-collecting-live-acceptance-in-progress).

## December 1 — Applied Benchmark memory profile; recovery headroom qualification

- [x] Publish exact `.16` resource candidate (#272, source `0f24a01`, CI
  `46806843303`) and apply PostgreSQL 1 GiB with the same container/postmaster,
  volume and CPU quota; kernel swap allowance remains zero.
- [x] Match full fingerprints for all 20 retained generations plus A before
  migration, afterward and after restoration (latest capture
  `2026-12-02T05:02:33.487697Z`). No retained data was removed.
- [x] Finish two independent complete recovery inventories in 148.852 seconds
  under 180 seconds. Preserve the 31.148-second nominal margin honestly.
- [x] Isolate API/operator startup readiness race. Initial restoration failed;
  corrected bounded readiness procedure restored original services in 63.684
  seconds. Application remains `.14`, generated/OFF; no new live acceptance.
- [x] Complete disposable ownership lock/event-loop and Linux resource tests;
  controlled signatures are candidates, not historical incident attribution.
- [x] Merge CI ordering #282 after exact Linux qualification passed in 414.688
  seconds under the unchanged 600-second budget and retained all original suites.
- [ ] Merge restoration regressions and finish test-only #275 on that base.
- [ ] Qualify Benchmark-only 300-second recovery and matching deployment bounds;
  leave ownership, SQL, integrity and legacy PP limits unchanged.
- [ ] Deploy qualified successor, verify archive permissions and fresh production
  OFF, then start Benchmark and measure live feeds, ACKs and real history.
- [x] Finish disposable inventory growth study: bounded digest-page prototype
  matched every full inventory and reduced median elapsed 13.25% at current
  synthetic size, 20.01% with 25% more rows. No live optimization deployed.
- [ ] After recovery adoption, qualify digest transport on Linux with restricted
  roles, native collation, duplicate/page-edge/corruption/cancellation cases and
  unchanged independent full readbacks; keep this outside the ON critical path.

See the [latest master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#latest-operational-checkpoint).

## December 1 — Earlier memory-profile candidate checkpoint

- [x] Implement a 300-second recovery allowance for the 4 GB Benchmark and verify it through the installed controller identity, deployment receipt and transition journal. The earlier rehearsal used 148.852 of 180 seconds. Its separate readiness failure remains recorded. [Deployment and recovery deadlines](../deploy/preprod/BENCHMARK_WATCH.md#deployment-and-recovery-deadlines)
- [ ] Qualify the new controller and matching deployment controls, then measure recovery and restoration against the current retained data.


- [x] Actual VM check: installed `.14`, same PostgreSQL process/container,
  all five services running, no OOM/restarts. Live profile remains restored/OFF.
- [x] Restore the loopback-only SSH tunnel and verify the visible dashboard.
- [x] Query 500 saved generated predictions: HTTP 200, 0.464 s, 186,462 bytes.
  This is not a real-market query during collection.
- [x] Implement exact named 1 GiB profile, default 512 MiB, full live/archive
  Compose propagation and sanitized resource receipts.
- [x] Implement OFF-only guarded migration; no quota change, PostgreSQL
  recreation, automatic rollback, collector ON or production action performed.
- [x] Pass local controller discovery: 394 tests, 29 expected environment skips,
  zero failures; all 59 CI-control unit tests passed. This is not native host acceptance.
- [ ] Pass full exact-source qualification and the new isolated native-CI phase.
  An earlier PR-merge native case passed the actual 1 GiB comparison. The push
  case's identity failure is diagnosed below; exact-source requalification remains.
- [x] Identify the native memory comparison's false replacement assertion:
  same container/process/configuration and identical complete mounts, different
  mount list order. Canonical full-record comparisons preserve every field and
  duplicate count; changed-mount regressions pass. Controller discovery now
  passes 403 tests with 29 expected skips. Linux/actual-host acceptance is pending.
- [ ] Capture fresh preservation proofs and measure the actual Benchmark
  recovery before normal successor CD and live 500-row acceptance.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-1-2026--dashboard-restored-memory-profile-in-qualification).

## November 28 — Benchmark .14 stopped; sustained acceptance failed

- [x] Capture actual `ownership.timeout` diagnostic at 14:30:04.056 UTC /
  8:30:04 a.m. Central, approximately 1h17m25s after ON.
- [x] Verify same container/process identities, no explicit OFF, no expired
  lease, no swap/OOM, and zero remaining archive backlog. All 41,874 saved
  WebSocket quotes are reported archived; retained A/B were not removed.
- [x] Capture cumulative ownership phase timings: full deadline 2,003.143 ms,
  query 85.105 ms; admission/connect/retry and future/loop delivery also cost
  time. The recorded callback-complete label does not prove a true result.
- [x] Correlate operator CPU throttling under its 0.25-core quota with the
  failure window. RAM exhaustion and container restart were not observed;
  exact scheduling/retry causation remains to be reproduced.
- [x] Check AWS directly: 2-vCPU/4-GB/80-GB Lightsail instance, healthy
  status checks and 73.85% burst capacity at the stop. Pre-stop five-minute
  CPU averaged 42.48%. Container CPU remains separately capped at 0.25 core;
  compare scheduling headroom before attributing the failure or buying capacity.
- [x] Implement and independently review one shared persistent private reader
  with fresh read-only transactions, ownership priority, bounded optional
  readers, physical-close accounting and safe pre-statement reconnect.
- [x] Pass native PG17 freshness, concurrency, cancellation, timeout, reconnect
  and actual operator startup/shutdown tests. Preference-read retries see fresh
  OFF/settings and remain finite; late ownership results remain rejected.
- [x] Run final local backend discovery: 754 tests, 67 expected skips, no
  failures; all 14 new native shared-reader/control/runtime cases ran without
  skips. Native Linux qualification and exact merged CI 46164241634 passed.
- [x] Merge #270 as `8dd3d5d` and publish `.15` (46188030402). No runtime
  deployment or fresh live acceptance is implied by publishing the package.
- [x] Capture all 20 retained generations and current A at 334,597 verified
  ACKs / zero pending / high-water 660,573 before maintenance.
- [x] Run actual current-size quiesced recovery: first inventory matched,
  second refused at the internal deadline, 157.215 s elapsed in the unchanged
  180 s budget. This failed; do not reuse the older smaller rehearsal.
- [x] Restore `.14` generated OFF via the normal controller at 22:00:23 UTC,
  with the same PostgreSQL and unchanged A counters. `.15` CD remains held.
- [x] Recheck full fingerprints after restoration: all 20 retained generations
  and current A match in 91.534 s; zero pending and no live authority confirmed.
- [ ] Qualify a separate PostgreSQL memory comparison. The 512 MiB cap showed file-cache
  churn and I/O; 1 GiB remains proposed, with no quota or guard change applied.
- [x] Benchmark the actual implementation offline: 80 identical callbacks each,
  fresh login median 2.739 ms/p95 5.374 ms; shared 0.163 ms/p95 0.244 ms.
  One retained backend PID observed fresh OFF; this is not VM latency evidence.
- [ ] Qualify an evidence-selected fix while preserving fresh authority and
  the two-second bound; no blind restart or deadline increase.
- [ ] Repeat four-hour and 24-hour stability on a qualified successor, then
  current-release A/B continuity. Neither long-run gate passed on `.14`.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--shared-reader-merged-adoption-held) ·
[Incident evidence](PLAN/evidence/benchmark-14-ownership-timeout-2026-11-28.json).
The success notes below are dated short-window evidence, not current health.

### December 1 offline supervisor fault checks

- [x] Isolated effective-feed status writes from desired-state enforcement. Offline tests keep a healthy book running through a failed status write, enforce pause, then recover the reporter. The active session labels pending reports unconfirmed. Benchmark acceptance is pending.
- [x] Added a focused Chromium CI check for private feed controls. The generated page must show a held reference, an unconfirmed report and an advancing WebSocket book while the source buttons affect only their chosen feed. CI requires the browser test to execute and pass.

- [x] Reproduced two OFF callbacks waiting behind occupied default-executor work, a failed feed-status write draining healthy readers, and a BTC reference persistence failure closing a subscribed book after a quote was saved in the fixture.
- [x] Gave the optional Polymarket BTC reference its own supervised Benchmark component under the Polymarket pause preference. A reference identity conflict left the book socket open and the next quote saved in the fixture. Native PostgreSQL preserved the original reference hash, queued the later book, and rejected a subsequent write after durable OFF. Live acceptance is pending.
- [ ] Verify that each proposed isolation change preserves the session fence, source-specific integrity errors and healthy quote collection. The recorded Benchmark incident remains an ownership timeout. [Failure-path audit](PLAN/OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md#december-1--broader-failure-path-audit)

## November 28 — Benchmark .14 deployed; sustained collection resumed

Current checkpoint: release `v0.2.0-pp.benchmark.14`, source `9a6f61b`,
CD Benchmark 46146966462 PASS. All three feeds resumed on the same A at
13:12:39 UTC / 7:12 a.m. CST, epoch 10. The earlier outage remains a gap;
short acceptance does not establish unattended or 72-hour success.

- [x] Merge ownership repair #263 and complete-origin preservation repairs
  #264–#266; exact merged Linux/native CI and publication passed.
- [x] Qualify the actual quiesced recovery sequence in 151.904/180 seconds;
  two independent full inventories matched under the unchanged limits.
- [x] Match all 20 retained generations and the frozen current A before/after
  deployment; keep PostgreSQL container and volume unchanged.
- [x] Verify both new-image hosted logins, then admit collection with a fresh
  read-only production-OFF proof. No production setting changed.
- [x] Authenticate immutable Supabase readback for fresh Coinbase, Robinhood
  and Polymarket records and compare their canonical bytes with local records.
- [x] Trace the browser's first observed quote for market 2997704: API snapshot
  5.560 ms after receipt, commit completion 13.684 ms, visible DOM interval
  29.793–126.293 ms, verified ACK 963.258 ms. Same event, bid and ask matched.
  A separate retained-log check confirmed the exact canonical first usable
  event. Browser timing is software based.
- [x] Repeat the pinned 500 local Coinbase history records while collecting:
  1.801 seconds end to end, 547,007 bytes, identical ordered IDs and values.
- [x] Verify current Grafana ingestion and Supabase scrape from actual raw
  sample timestamps. Health/feed/ACK series are fresh; first-quote timing
  panels remain empty in the five-minute view and use separate trace evidence.
- [x] Finish the complete 13:15–13:30 UTC market with all three feeds,
  3,430 dashboard SSE updates and no observed OFF/disconnect/wrong-market book.
  Visible DOM matched 3,335/3,336 distinct WS identities; one had no render
  confirmation. Successor quote also matched PostgreSQL and hosted history.
- [ ] Complete the first four hours without a collector stop, growing archive
  backlog or identity/lease drift.
- [ ] Continue to 24 hours if healthy; prove current-release three-feed A/B
  dashboard/history continuity before considering the 72-hour rollout.
- [ ] Separately qualify component writer confinement and continuous handoff;
  full collector replacements still require their existing maintenance route.

At 13:18:38 UTC, all feeds were enabled and fresh; A had 242,466 ACKs,
15 pending records, oldest age 1.226 seconds, and no observer API/SQL errors
or OFF/identity mismatch. This is a dated sample, not a future guarantee.
The VM had approximately 2.66 GiB available at 13:19 UTC. The heavy recovery
reads did hit PostgreSQL's separate 512 MiB cache limit and I/O/reclaim pressure,
with no OOM or swap. A larger PostgreSQL cap needs a separate controlled test;
it does not prove the cause of the earlier ownership timeout.

[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--benchmark-14-recovery).
[Actual checkpoint evidence](PLAN/evidence/benchmark-14-recovery-live-checkpoint-2026-11-28.json).
Earlier entries preserve their dated results and open gates at that time.

## November 28 — Later ownership timeout; current Benchmark OFF

The `.13` short-market test passed, but the collector stopped at 09:51:04 UTC
with `ownership.timeout` while its lease remained valid until 09:53:03.
At 10:17:52 UTC, A was epoch 9/OFF with 235,755 verified ACKs and zero pending.
The same containers remained installed; no recovery or A/B swap was performed.

- [x] Capture fresh dashboard/operator status and bounded native logs.
- [x] Distinguish this ownership deadline from the fixed status503 expiry bug.
- [x] Link the [repair and acceptance plan](PLAN/OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md)
  into the master map: diagnostics, bounded control-path repair, native fencing
  tests, safe adoption, four-hour/24-hour observation, then current-release A/B.
- [x] Instrument/reproduce individual ownership-check phases offline: ten
  focused native/scheduling/import/deadline tests passed; actual incident phase
  remains unknown because the deployed release lacks these timings.
- [ ] Qualify the implemented isolated-worker/monotonic-deadline candidate;
  no live adoption yet and actual incident cause remains unproved.
- [x] Merge ownership repair #263 (`ca2e082`) after exact head push/PR CI;
  local backend 735 cases/67 skips, ten focused ownership regressions,
  controller 332 cases/nine skips and CI controls 58 cases passed.
- [ ] Repair complete-origin preservation scans: the actual 235,755-row A
  digest hit the unchanged 19-second statement limit before any CD dispatch.
- [x] Implement and independently review bounded snapshot cursor hashing;
  native 235,755-row parity passed, controller 338 cases/12 skips and CI
  controls 58 cases passed. Linux-container cancellation and actual VM full
  inventory are still required before adoption.
- [x] Merge #264 (`641a052`) after exact head and merged-source CI. All three
  pinned Linux-container role/cancellation tests actually ran and passed.
- [ ] Repair generic metadata sorting: real full inventory at 11:25 stopped
  on `raw.events`' 64 MiB temp-sort guard before entering the outbox cursor.
  A stayed OFF/epoch 9/235,755 ACKs/zero pending; no CD. The 437,064-row raw
  table now drives the bounded host-hash merge and exact collation proof tests.
- [x] Implement bounded generic identity-hash runs with per-run integrity
  checks; reproduce old temp spill and match native oracle on 437,064 generated
  rows. Independent ordering/storage tests passed; local controller 356/18
  skips and CI controls 58 passed. Linux CI and real full-inventory retry on
  the corrected source remain open; no deployment or re-arm yet.
- [x] Merge #265 (`6a24faa`) after actual Linux/native CI passed. Its complete
  read-only VM inventory at 12:05–12:09 UTC matched prior immutable outbox
  proofs and preserved current A, but took 271.275 seconds. This supersedes
  the pending Linux/full-pass notes above without qualifying deployment.
- [ ] Reduce measured full-inventory cost: native-order exchanges consumed
  160.958 seconds, separate origin-descriptor scans 35.001 seconds and full-row
  hashing 45.889 seconds. Qualify native ordered metadata streaming and one
  complete all-origin descriptor snapshot, then repeat the full read-only pass.
  Current projected normal/recovery costs exceed their unchanged limits;
  collector remains OFF and no CD has been dispatched.
- [x] Qualify smaller native metadata streaming offline: five real PostgreSQL
  ordering/snapshot cases and twelve cursor/resource cases passed. Generated
  437,064-row parity took 4.363 seconds with one 30,816 KiB native sort; this
  is not a Benchmark timing or 72-hour capacity result.
- [x] Measure #266 head's actual full native-stream pass: 78.867 seconds,
  exactly matching all 11 tables/15 origins, with current A unchanged.
- [ ] Qualify recovery headroom before deployment: two measured passes plus
  23 seconds of cleanup reserve total 180.734 seconds before other recovery
  work. Keep collection OFF; reduce session/transfer cost and test again.
- [ ] Review a bounded fix, qualify recovery and sustained collection.
- [ ] Prove the current three-feed A/B swap with dashboard/history reads.

[Current checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--later-ownership-deadline-failure-benchmark-off).
Earlier success entries below describe their dated acceptance windows.

## November 28 — Benchmark .13 full-market recovery passed

Current checkpoint: three-source collection remains ON after acceptance.
The SQL bracket verified 18.50 ACKs/s against 18.53 arrivals/s, pending 22→43,
peak 106 and oldest ≤2.791s. Its 61 samples had a 30.07s largest gap; the browser
recorded no OFF indication or stream disconnect. Two naturally
occurring status 503 ticks renewed the same lease on their next successful
checks. This is short-workload acceptance, with long-window gates below open.

- [x] Merge heartbeat recovery #260 and bounded complete-origin inventory #261.
- [x] Pass exact source CI 46121217434, publication 46121710046 and
  generated CD 46121823426 on source `4741ce0`.
- [x] Preserve the same A and all 20 older generations; resume all three feeds
  at 07:43:41.286164 UTC in epoch 8 with authenticated hosted matches.
- [x] Repeat the identical 500-row local history HTTP page: 0.671619 seconds
  including JSON decode, unchanged 547,007-byte body and full response SHA.
  Same writer stayed enabled before and after; all three feeds ran.
- [x] Match a 07:45 rollover quote through API publication (11.080 ms),
  post-commit observation (33.427 ms) and verified hosted ACK (1.137974 s).
- [x] Finish the entire 07:45–08:00 market and successor/tail to 08:01:40.
  Same epoch/session continued; two real status 503 ticks recovered before
  expiry. No post-ON OFF or SSE disconnect was observed.
- [x] Live quote publication p95 170 ms/max 473 ms, with zero over five seconds.
  Browser arrival-to-matching-DOM p95 26.2 ms; one coalesced display update.
- [x] Verify combined Grafana scrape, source progress, bounded archive lag and
  the earlier real collector-stop email-provider alert. Inbox unverified.
- [ ] Qualify durable capture/handoff and 72-hour rotation/retirement separately.

The healthy renewable watch was left ON after this diagnostic. A first rollover
and local HTTP page do not prove lossless shutdown, indefinite rotation or
72-hour retirement. [Current checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--heartbeat-recovery-qualification).

## November 28 — Benchmark deployment inventory

- [x] Locate the `.12` deployment failure in the preservation check before the
  schema migrator ran. PostgreSQL reached its 64 MiB temporary-file limit
  hashing the active origin's 98,058 archived outbox envelopes.
- [x] Enumerate all stored origins against the allowlist and hash each
  occupied ID range in one statement snapshot per origin. Sparse IDs, changes
  to envelope contents and changes to ACK timestamps retain their original
  checksum semantics.
- [x] Reproduce the spill on isolated PostgreSQL 17 at 2 MiB work memory.
  The bounded query matched a streaming oracle for all 98,058 synthetic rows
  in 539 ms with zero temporary blocks in the measured plan. The existing
  Benchmark origin passed a read-only run in 16.059 s including SSH overhead.
- [x] Complete successor `.13` CI, guarded deployment and a full live market
  on the same A; see acceptance above. Retained data stayed protected.

## November 28 — Connection-capacity profile adopted on Benchmark

- [x] Merge and independently qualify #256/#257 with unchanged server/role caps.
- [x] Adopt exact `.11` source `1b232c2` through CI, publication and CD 46116573223.
- [x] Preserve current A and all 20 older retained-generation fingerprints.
- [x] Resume all three feeds; match local events and authenticated Supabase revisions.
- [x] Prove actual 500-row dashboard HTTP read in 0.689 seconds while the same
  writer remains enabled. These are local Coinbase reference events, not the
  separate pinned 500-row archive verifier.
- [x] Verify reader separation, budget/mounts, renewals and uncluttered live UI.
- [x] Complete the successor market-boundary/backlog observation in `.13` above.
  The `.11` attempt had stopped with `ownership.lease_lost`, epoch 7/OFF,
  98,058 verified ACKs and zero pending; that failed result is preserved.
- [ ] Qualify collection-preserving collector upgrades and long-window retirement.

The canonical WebSocket old-to-new receipt gap was 627.356 seconds, including
an independent old `.7` ownership timeout before maintenance. The first older
failure had a proven app-role connection-cap refusal; the second timeout's
cause remains unresolved. Final `.11` sampled throughput was about 20.12 verified ACKs/s, with all
9,479 new envelopes ACKed. The stop was traced to a private status HTTP503
permanently latching the host watch held, skipping renewals until lease expiry.
The narrow transient-status fix merged in #260 after independent review and exact CI.
CPU throttling is present inside the operator cgroup despite host RAM headroom;
no blanket availability claim follows. The future handoff design adds no live
authority. [Current checkpoint and evidence](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--local-connection-budget-adoption).

## November 28 — Heartbeat availability regression, offline

- [x] Limit temporary heartbeat retry to HTTP 503 from authenticated collector
  status. Retry fresh binding/status/worker/owner proof without extending the
  old deadline, using stale status, minting a permit or restarting an expired
  or transferred owner. Authentication, renewal and drift refusals stay fatal.
- [x] Offline controller tests cover recovery, persistent unavailability and
  expiry, explicit OFF, owner transfer and binding/worker/origin drift.
- [x] Independent review and exact-head CI passed; #260 merged.
- [x] Successor `.13` publication and Benchmark recovery.
- [x] Full-market live acceptance above.

## November 27 — Sustained collection and archive capacity in progress

The next authorized checkpoint enables sustained three-source Benchmark
collection, tests exact-byte archive packing and audits active-window,
freshness and backlog alerts. Short live storage tests passed. Long-volume
72-hour retirement and combined-release A/B acceptance still need proof.
[Current checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--sustained-benchmark-collection-and-archive-capacity).

The [delivery checklist](PLAN/INTELLIGENCE_REBUILD_PLAN.md#delivery-checklist)
separates merged implementation from live acceptance. Exact `.7` source
`7bff42a` passed CI and Benchmark CD 46110209884. The watch ran from
11:08:18 p.m. Central and completed the full-market sampled throughput and
exact readback checks. It became OFF at 11:34:54 p.m. after the local app role
hit its eight-connection limit; diagnostics and connection admission are being
corrected before unattended readiness. All 20 retained generations matched
before admission. The collector recovered at 11:39:48 p.m. Central. API-only
PR #253 and layout PR #255 passed live `.9` replacement at 11:43:27 without
changing that collector session or process. Browser reconnection caused a
6.37-second display gap. Capacity corrections #256 and #257 merged with
qualification tests; live adoption subsequently passed in `.11` above; unattended readiness remains open.
See the current checkpoint for evidence and limits.

### Dashboard hydration query and health checks

Dashboard hydration uses one read session, skips candle rows the response
does not use, and selects only the needed quote columns. On disposable
PostgreSQL 17, 160 alternating calls per version returned identical price,
quote, feature and prediction data. Median hydration fell from 7.092 ms to
4.067 ms and p95 fell from 11.773 ms to 5.651 ms. This is a local fixture
measurement. Discovery and hydration report separate health so one
successful read cannot clear the other loop's failure. Recheck on Benchmark
under live collection and concurrent history reads.

### Public dashboard database connections

The successor Benchmark profile uses the existing read-only PostgreSQL role
and limits its single API process to two local sessions. Disposable PostgreSQL
17 passed both history routes and chart retrieval with all eight application
slots exhausted. A third simultaneous public page got HTTP 429, and live
state remained available. Local credentials, role limits and deploy status on
the running watch are tracked in the [Benchmark procedure](../deploy/preprod/BENCHMARK_WATCH.md#local-database-budget-for-the-public-dashboard).
The operator shares six physical app sessions across its feed and control writes; calculations use two. Ownership/status reserve a separate reader. Cancellation, failed commits and reacquired slots passed against disposable PG17. Live adoption used the explicitly authorized `.11` maintenance window; collection-preserving collector handoff remains future work.

### Dashboard-only delivery

The qualified operator entrypoint builds a separate release image, checks
migration, host and writer identity, and replaces only the API service.
Disposable tests passed migration/build drift rejection and isolated API
rollback both before and after HTTP readiness. Live `.9` replacement preserved
collector identity and write/ACK progress, with a measured 6.37-second browser
display gap. The current checkpoint links the exact acceptance receipt.
[Operator procedure](../deploy/preprod/BENCHMARK_WATCH.md#dashboard-only-replacement-while-collecting).

## November 27 — Ignore local environment file copies

Git ignores space-suffixed environment copies such as `.env copy`. Filename
checks confirmed coverage at the repository root and in nested paths, and
confirmed that `.env.example` remains trackable in both locations.

## November 27 — Robinhood and three-feed live acceptance passed

Benchmark .6 displayed Coinbase, Polymarket US and Robinhood simultaneously.
All 152 Robinhood observations matched local PostgreSQL and authenticated
Supabase readback. All 151 sampled Robinhood display updates matched their
event identities and values. The run drained 2,915 of 2,915 verified ACKs.
The dashboard gives baseline UP and DOWN equal prominence and shows
Robinhood's per-poll price movement separately.
[Master checkpoint and evidence](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--three-btc-feeds-saved-and-displayed-on-benchmark).

### Exact archive page packing

Pending structured writes now fill pages using the canonical envelope bytes,
including array brackets and separators. Disposable PostgreSQL 17 verifies
the 50-row limit, the 256 KiB ceiling, retry identity, and exact-fit and
oversized first rows. In a full write, verified readback and local ACK replay
of the first 1,000 retained Benchmark .4 rows, the exact packer used 25 pages
with a median of 41 rows. The previous packer used 51 pages with a median of
18. End-to-end elapsed was 2.412–2.420 seconds versus 2.651–2.761 seconds
in disposable PostgreSQL 17 over a local Unix socket. PP-to-Supabase throughput
still requires a live run. The pending-tail query used the existing partial
index to fetch 50 pending rows behind 2,000,000 acknowledged rows.
A new Benchmark watch generation records its exact cumulative ACK count in the local ACK
transaction. The Benchmark watch also registers its dashboard quote counter at
collector startup. A restart starts a new display count while previously
created quote backlog and idempotent retries remain excluded. This replaces a
15-second display query that took 301 ms and touched 61,903 shared buffers on
the retained .4 market. Existing retained generations keep their prior state.
[Read-only Benchmark query plans](PLAN/evidence/benchmark-retained-04-query-plans.json) ·
[Paired timings](PLAN/evidence/benchmark-exact-outbox-1000.json) ·
[Pending index plans](PLAN/evidence/benchmark-outbox-index-two-million.json) · [Archive capacity checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--freshness-and-prediction-history-acceptance-measured).

### Long-window readback qualification

A disposable two-database PostgreSQL 17 test verified 195 pages across four
invocations while a successor wrote. The terminal check left both partitions
attached. A real Supabase inventory/version adapter and a safe final
retirement proof are still required. [Evidence and remaining gates](PLAN/LONG_WINDOW_QUALIFICATION.md).

## November 27 — Freshness and history acceptance completed

Benchmark .4 completed the full 9:00–9:15 p.m. Central market. Same-event
receipt to API was 6.96 ms, browser 113–157 ms, PostgreSQL commit 21.82 ms
and verified archive ACK 887.86 ms. All 170 predictions matched hosted
projections; disposable A/B and hosted-only reads matched. All 18,842 rows
drained to verified ACKs. Sustained arrivals exceeded archive throughput,
so the measured backlog remains a follow-up. Benchmark .6 subsequently
verified the Robinhood display and archived observations.
[Evidence and next checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--freshness-and-prediction-history-acceptance-measured).

### Local history admission regression passed

Overlapping requests to one reader are rejected, cancellation holds that
reader's slot until its worker exits, and market and prediction readers can
run concurrently. Local PostgreSQL 17 page-read evidence and the outstanding
hosted concurrency measurement are in the
[master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#local-history-admission-regression).

## November 27 — Three BTC feeds on Benchmark

Robinhood v1 BTC-USD authentication and price reads passed from the 4 GB VM.
The follow-up adds one-second polling, a separate dashboard reference card,
guarded PostgreSQL persistence and scoped Supabase readback. Native PostgreSQL
and browser tests passed in the implementation agent's fixtures. Live
three-source collection and archive acceptance remain pending.
[Current plan](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--add-robinhood-btcusd-to-the-benchmark-checkpoint).

## November 27 — Benchmark freshness and prediction-history implementation

The new Benchmark run has an isolated archive scope and retains earlier
generations. Dashboard, ingestion and history changes are developed in parallel
and qualified together. [Acceptance plan](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--forecast-visibility-feed-freshness-and-prediction-history).

## November 27 — Full Benchmark market and hosted readback

Market 2976913 completed. The first WebSocket quote reached FastAPI in 84 ms
and verified Supabase ACK in 1.645 s. The same 500 local events passed the
four-second page target during collection. The final outbox drained. Quote
age under sustained load, calculated-field availability and live cross-tier
History remain follow-up work. [Timing evidence and next checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--live-display-measured-on-benchmark).

### Feed persistence follow-up

On disposable PostgreSQL 17, the same 180 ticks committed in 0.127–0.132 s
using a single connection and a fresh transaction per tick. The separate
connection-per-tick runs took 0.984–0.992 s. Delayed-writer fixtures exercise
Coinbase buffering and publication of the newest Polymarket index bucket
before its write. Live VM source age and outbox lag remain to be measured.
[Experiment and live measures](PLAN/PP_COINBASE_TIMING_DIAGNOSIS_2026-11-19.md#november-27--bounded-feed-writers-on-disposable-postgresql-17).

### Robinhood reference acceptance profile

The next optional reference smoke has an isolated Benchmark origin ending in
`-03`. Both preceding display origins stay in retained inventory. The
operator alone mounts the Robinhood signing files. An independent PostgreSQL
17 fixture checked that the new history roles cannot read either earlier
display origin. Live acceptance requires a fresh Robinhood BTC/USD bid and
ask, the exact local observation and a matching hosted receipt and projection.
A market-data halt keeps previous observations and their source age visible.

### Reference movement and live baseline display

The Market dashboard shows equal-size UP and DOWN baseline probabilities, and
clears both when the model abstains. The Robinhood card compares consecutive
recent valid polls, showing the USD change and distinguishing unchanged,
stale and unavailable observations. A fresh collector starts with no prior
comparison. These changes are covered by a real Chromium test.

### Robinhood v1 midpoint persistence

A signed v1 BTC-USD request on 4 GB Benchmark returned Robinhood's provider
price, both spread-inclusive sides and a nanosecond retrieval time in 155 ms.
A generated fixture carried three polls through a real local PostgreSQL writer
into a second PostgreSQL 17 database using the private Supabase schema and
restricted writer/reader roles. The independently read revisions matched the
raw responses, price, timestamps and hashes. Chromium displayed three separate
BTC sources, aged the Robinhood price and showed an unavailable midpoint for a
crossed book. Live collector and hosted verification are pending on a successor.
[Collector and storage contract](../backend/postgres/APPLICATION.md#robinhood-v1-btcusd-history).

### Auxiliary Robinhood BTC/USD quote reader

Three signed Robinhood Crypto v2 BTC-USD GETs returned prices on the 4 GB
Benchmark while its collector was off, November 28 02:36 UTC. HTTP round trips
were 163.211 ms, 27.181 ms and 31.252 ms. All three responses had a higher bid
than ask, including 59,950.81 / 59,950.75. Those samples retain both prices and
a crossed-book flag with an empty midpoint. The responses also supplied a
provider timestamp outside the published schema. Its exchange-time meaning is
unknown. No prediction consumed these quotes. [Observer contract](../backend/postgres/APPLICATION.md#robinhood-btcusd-quote-observer).

### Dashboard model readouts

The Market view now keeps the latest local decision for the same market alongside
the live Gaussian estimate. An expired input suppresses the live probability;
the saved decision retains its original time, model and snapshot. Native
PostgreSQL 17 passed the indexed lookup through API hydration. Chrome verified
a saved abstention remained visible when the live estimate expired and cleared
on market change. The History form also offers saved predictions for a selected
market and time range. Its browser test uses an archive response fixture.
Benchmark acceptance remains in the [current checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--live-display-measured-on-benchmark).

## November 27 — Combined dashboard release on the 4 GB Benchmark

The [Benchmark deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46091017341)
passed API, SSE, PostgreSQL and recovery checks on `446d81d`. The collector
was off. Over a full 15-second refresh, the Market tab fetched state and its
Coinbase chart and held its SSE connection. Opening History fetched saved
forecasts and context, opening Models fetched the current model, and opening
System fetched service status and history. [Deployed Chromium request trace](PLAN/evidence/pp-benchmark-deployed-dashboard-2026-11-27.json).
The new display generation then reached READY_OFF with zero enabled or leased
collectors. All 17 prior generations matched their pre-deployment fingerprints.
The full quote-to-hosted-readback measurement and the 500-event page under
collection remain open in the [master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--live-display-and-independent-persistence).

### November 27 — History in the browser and the next Benchmark run

Four Chromium reads of the same 500 events produced identical ordered IDs,
values and rendered columns. Submit to two rendered frames took 79.6 ms with
A/B attached, 77.4 ms with A also archived, 96.0 ms with A served from the
archive and B local, and 83.8 ms with both served from the archive. These
were generated events in disposable PostgreSQL and a verified object fixture.
[Timing and hashes](PLAN/evidence/pp-market-history-browser-2026-11-27.json).

The idle Benchmark chart read 3,126 Coinbase rows and produced 58 chart points.
Its measured database execution took 37 ms. Keep the existing chart query
for the live comparison. See the [master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--live-display-and-independent-persistence)
for the separate live quote, history-load and archive acceptance criteria.

## November 27, 2026 — Live quote display and archive candidate

The collector has a default-off direct socket writer with independent
latest-quote delivery to the existing FastAPI SSE dashboard. Native PG17
qualification blocked the writer, observed the exact quote on SSE, released
the write, and checked the raw/content hash against the acknowledged
structured envelope using the fixture transport. The isolated browser smoke
used a generated quote, local FastAPI, Chrome, PostgreSQL 17 and the fixture
archive. [Matched timing sample](PLAN/evidence/pp-quote-display-local-2026-11-27.json). No live Benchmark or hosted
archive latency is established. Next gate and subsequent history work are in
the [master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#november-27-2026--live-display-and-independent-persistence).

### November 27 — Recover quiet Polymarket quote sessions

Local tests reproduce and fix an expired subscription surviving rollover.
An active market with 30 seconds of usable WebSocket silence can recover
through a bounded official REST book probe and the existing PostgreSQL writer.
Recovered quotes retain their REST feed provenance and receive a verified
structured archive revision. A native PostgreSQL test read back the exact
payload through the restricted hosted-schema reader and verified the
WebSocket-only ACK total stayed unchanged.
The tests cover REST failure and empty books, pause, late responses, exact
quote values and bounded subscriptions across four rollovers. Live Benchmark
acceptance remains pending.

### November 27 — Polymarket reference and book quantities

The official asset-prices endpoint returned BTC/USD OHLC and publication
counts in one-second buckets. The Benchmark reader preserves each real
publication's bucket timestamp, OHLC, tick count and observation time, and
offers a distinct reference value on the dashboard event stream. Existing
Coinbase feature inputs remain separate. A native PostgreSQL 17 test stored
the reference once and verified its local hash and acknowledged structured
archive envelope using the fixture transport. Hosted verification remains
pending. [Implementation](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/227)

For a previously archived live-origin snapshot, Benchmark PostgreSQL and
Supabase returned identical feature values, quality, evidence and linked IDs
and hashes. The original Gaussian baseline replayed to 0.47708578418299974 on
each copy, matching the saved prediction. [Read-only replay evidence](PLAN/evidence/pp-benchmark-hosted-baseline-replay-2026-11-27.json).

## November 27, 2026 CST — Same-socket BTC rollover observed on 4 GB PP Benchmark

At the 3:45 p.m. rollover, one direct WebSocket was already streaming the
current BTC 15-minute market. The observer added the next market on that
connection once the REST catalog returned its slug.

| Event | Seconds after rollover |
| --- | ---: |
| Last complete REST catalog pass without the next market | 8.552 |
| First next-market slug and official price to beat of $59,761.70 | 13.450 |
| Next-market subscription sent on the existing socket | 13.459 |
| First usable WebSocket quote for the next market | 13.473 |
| First usable REST book quote for the same market | 65.503 |

The catalog ran every five seconds and the REST book every two seconds.
The book returned 26 HTTP 404s before its first usable response. The socket
quote arrived 23 ms after discovery and 52.030 s before the matched REST
book response in this run. The polling intervals bound when we could
observe availability. This measured one observer rollover, with no
collector, database or application deployment changes. Canonical commit
and dashboard delivery remain open. [Timing evidence](PLAN/evidence/pp-benchmark-held-socket-rollover-2026-11-27.json)

## November 25, 2026 CST — WebSocket client comparison complete

The local observer ran from 6:31 to 6:46 p.m. CST on the same BTC
15-minute slug for all three readers. All used the full market-data
subscription. Capture began about 89 seconds after market open and
continued past the 6:45 p.m. close. No socket errors were reported.
The run did not write to PostgreSQL, Supabase or either deployment.

| Client | First usable quote from connect start | Usable messages | Median vs. direct | p95 vs. direct |
| --- | ---: | ---: | ---: | ---: |
| Direct Python WebSocket | 619 ms | 7,455 | — | — |
| Official Python SDK 2.4.1 | 215 ms | 7,473 | −0.26 ms | +56.55 ms |
| Official JavaScript SDK 0.1.1 | 302 ms | 7,465 | +0.84 ms | +56.62 ms |

Latency deltas use the same 2,747 updates present in all three captures,
matched by market, exchange transaction timestamp and exact top-of-book
prices. Negative means the SDK callback arrived first. Startup numbers
are one connection per client with staggered starts and different first
updates. Delivery deltas include exchange fan-out, network, and local
client and process scheduling. This test did not measure rollover,
reconnect, persistence or dashboard latency.

Keep the direct client for the default-off live quote source. REST still
supplies official market terms, including the BTC price to beat, and
fallback quotes. The next 4 GB Benchmark smoke measures WebSocket receipt
through durable commit and dashboard API visibility.

[Sanitized SDK timing evidence](PLAN/evidence/polymarket-ws-sdk-comparison-2026-11-25.json) ·
[Master roadmap](PLAN/INTELLIGENCE_REBUILD_PLAN.md)

## November 25, 2026 CST — 4 GB Benchmark single rollover passed

The 3:45 p.m. CST BTC 15-minute rollover passed on
`v0.2.0-pp.benchmark.1` (`93558b2`). Matched evidence for market 2915937
showed first quote at 9.746s on WebSocket, 14.785s on early REST, and
18.848s on canonical REST. The canonical commit took 160ms from receipt.
The dashboard API returned that quote 946ms after receipt, at 19.794s
from rollover. REST remained the only writer.

Ten conflicting Coinbase candle revisions were rejected while Polymarket
continued writing, with the collector ON in all 35 live database samples.
The 4 GB VM had at least 2,755 MiB available, zero swap activity and zero
OOM kills. Full memory pressure accumulated 17.2ms during capture. These
are measurements for one matched window.

The collector is durably OFF. All five retained generation fingerprints
matched. The isolated smoke's 5,356 outbox records remain on Benchmark.
Cloud writes, storage rotation and retirement stayed off. Production was
unchanged and the old 2 GB PP host remained frozen. Institutional gRPC is
pending access.

[Exact CD acceptance](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45704911568) ·
[Sanitized rollover evidence](PLAN/evidence/pp-benchmark-single-rollover-2026-11-25.json) ·
[Master roadmap](PLAN/INTELLIGENCE_REBUILD_PLAN.md) ·
[Detailed PP handoff](PLAN/PP_WEBSOCKET_COLLECTOR_HANDOFF_2026-11-25.md)

## November 25, 2026 CST — Single-rollover smoke profile

The PP smoke profile uses a fresh, exact local origin, one generation and a
540-second collector lease. The existing pending-outbox cap remains in
force. The smoke preserves its local rows and does not run cloud sync,
rotation or retirement. The original four-window profile remains unchanged
for its own scope. Normalized Compose, isolated PostgreSQL preparation and
operator control tests passed locally. Exact CI, the installed controller
identity, deployment and the live Polymarket rollover remain evidence gates.

## November 25, 2026 CST — Reuse PP33 quote timing evidence

- **Transport comparison recorded.** PP33 captured four same-market REST
  and WebSocket windows, with one complete collector-to-dashboard trace.
  The four-window comparison does not need to run again.
- **Candle revision regression passed.** PR #216 merged into preprod after
  exact-commit CI and isolated PostgreSQL tests. Deployed behavior remains pending.
- **Next PP check.** Verify advancing Polymarket writes and a fresh dashboard
  quote across one rollover on the fixed release. Broader Coinbase fault
  isolation and I7 acceptance remain open.

[Master roadmap and PP33 evidence](PLAN/INTELLIGENCE_REBUILD_PLAN.md)

## November 24, 2026 CST — Scoped four-boundary controller ready for CI

The diagnostic runtime prepares one exact fresh PP origin and a separately
owned structured worker. Its collector permit binds a **4,100-second**
lease and an unused initial generation. Trace is enabled only for the
diagnostic operator. No market-pair rotation, raw archive worker or
retirement permission is included. The existing 10,000-pending-row
limit remains in place. Hosted proof and the running scoped drain are
required before the one-use ON permit can issue or be consumed.

Normalized Docker Compose, disposable PostgreSQL 17 preparation and
lease tests, and the host control suite passed locally. The disposable
fixture proved that the prior writer was unchanged and re-preparation
after admission was held. The production fence and previously sealed
data were outside these tests. A read-only hosted inventory found zero
of the new roles and zero matching policies in the shared history schema.

Open gates are exact CI, controller installation and identity qualification,
the source/image-bound PP release, and separately authorized provisioning
and readback verification of the two new PP-only hosted history roles.
No live comparison has started.

## November 24, 2026 CST — PP WebSocket authenticated. Boundary deployment pending.

A one-shot official Polymarket US markets handshake succeeded from PP32
using only the key pair found in the developer checkout's private `.env`.
The probe used temporary protected read-only mounts, then exited. It did
not subscribe or place orders. The two file settings were not present in
the deployed services. Offline tests cover the status-only handshake.

The fresh PP boundary origin now has a local structured-only worker
contract and a review-only hosted role template. Disposable PostgreSQL 17
verified isolated writes and reads. The reader has no mutation privileges
and the writer's scope excludes other origins and raw coverage. No hosted
roles or credentials were created. The controlled live host profile,
qualified successor release, and independent hosted drain proof remain
prerequisites for admitting the collector. The prior origins remain
sealed, and the normal 10,000-row pending limit still applies.

## November 24, 2026 CST — Quiet retained-B history passed. Boundary trace pending.

PP32 read and verified the exact first 500 retained trial06 B rows
(828,368 canonical bytes) with both collectors off. The first hosted
session took 2.643s end to end. Three fresh read-only transactions on the
reused session took 1.954s, 2.236s and 1.850s. All four met the 4s page
target. The separately replayed 54 hosted SELECTs took 5.327ms of planning
and 5.774ms of execution under the same reader. The replay returned plans
instead of result rows. It cannot measure pure transfer or attribute the
exact server time of the original runs. The quiet page does not justify a
new index or RPC.

Over 19 quiet samples, available RAM ranged from about 933 to 985 MiB.
There was no swap or OOM activity, and cumulative memory-some pressure
rose by 957 microseconds over 90 seconds. Keep the 2 GB VM for the matched
boundary test. The separate 1 GiB deployment guard had low headroom.
Concurrent memory-pressure attribution remains open.

Trial07's earlier dashboard samples found consecutive market IDs about
20–26 seconds after the boundary. Fresh quote samples arrived about
26–132 seconds after the boundary. Those observations cannot identify
the first usable receipt, durable write acknowledgement, or the effect of
pre-discovery and WebSocket on those same markets.

The offline trace tools capture request, usable receipt, acknowledged
canonical writes and API visibility, and independently sample CPU, memory
pressure, I/O and backlog. PP has no configured Polymarket US WebSocket
credential. Both its generic live origin and trial07 end in verified sealed
partitions. Before a live comparison, qualify a dedicated PP diagnostic
origin and release with opt-in trace, the existing sole-collector fencing
and an independent structured drain scoped only to that new origin. Keep
the normal 10,000 pending-row limit. Trial07 produced 50,432 structured
rows across its two main windows, so a comparable run without the drain
would run out of queue headroom. Keep retirement off for this diagnostic.

[Quiet profile and previous dashboard observations](PLAN/evidence/pp32-retained-b-500-quote-diagnostics-2026-11-24.json).

## November 24, 2026 CST — PP32 trial07 passed A → B → fresh A

PR #213's paged preparation shipped in PP32 (`41955cf`).
[Exact push CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45437111470)
and [generated CD](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45438977810)
passed. The 1 GiB memory guard stayed in effect and the temporarily paused
host units were restored. All five retained trial05 and trial06 fingerprints
matched after deployment.

An initial read-only launcher stopped before readback because trial06's
transition journal had been archived when PP31 attempted trial07. Matching
the root-owned historical journal and the current stopped trial07 journal
allowed the exact read-only audit. It verified **56 structured pages and
50 raw objects in 195.076 seconds**, leaving **44.924 seconds** of 240 and
clearing the 210-second admission condition. Retained B remained attached.

Trial07 A started at **10:45:10 a.m. CST**. One collector session completed
both elapsed windows and switched from A to B to a distinct fresh A.

| Sealed slot | Collection window | Verified structured rows and raw objects | Full readback | Seal to local removal | New Polymarket quotes in successor during verification |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 30m 24s | 25,533 / 48 | 230.812s | 6m 48s | 34 |
| B | 30m 03s | 24,899 / 47 | 225.498s | 6m 46s | 33 |

Both partitions were physically absent after verified readback, with exact
dashboard history and calculation parity afterward. Terminal fresh A had
**50 Polymarket quotes**, 5,030 raw events and 5,458 structured acknowledgements.
Final readback verified all 11 objects and the structured rows. The terminal
partition remains attached. PP collection and archive workers are OFF.
Production's existing collector fence is still active. The final read-only
comparison matched all five retained trial05 and trial06 fingerprints.

The collector stayed enabled during market rollover gaps. At two sampled
15-minute boundaries, the next market's quotes became fresh about two minutes
after the boundary. The observer also recorded ten initial local tunnel
connection errors before the tunnel was reopened. Among 799 successful PP
samples, maximum health/state timings were 387/423 ms. These results close
the trial07 elapsed-window test. I7 full freshness and 72-hour production
qualification remain open.

[Trial07 evidence](PLAN/evidence/pp32-trial07-admission-2026-11-24.json).

## November 24, 2026 CST — PP31 deployed and indexed retained B passed

A bounded pause of the modem service and the multipath daemon and socket
raised available RAM from 1,062,832 to 1,080,964 KiB. The modem service had
no modem and the host had no multipath mappings. The existing 1 GiB deployment
floor passed. All three units were restored after
[CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45341880562)
passed with collection OFF. The prior trial05/06 fingerprints matched.

The read-only audit proved the exact installed full outbox index valid,
ready and live. It verified all **56 structured pages and 50 raw objects**
in **187.906 seconds**, leaving **52.094 seconds**. This clears the
210-second gate for one trial07 live attempt. Retained trial06 B remained
attached. No retirement authority came from this audit.
[Indexed audit evidence](PLAN/evidence/pp31-indexed-trial06-b-read-only-2026-11-24.json).

Both trial07 preparation attempts stopped before collector activation and
restored generated mode. Neither 30-minute window ran. A rolled-back run of
the deployed preparation pinpointed PostgreSQL's five-second statement timeout
(SQLSTATE 57014) in the trial05 A outbox fingerprint query. No trial07 writer
or generation was created.

A read-only PP31 probe paged the retained outboxes by ID under the same
20-second aggregate and five-second statement budgets. All three exact
digests matched across 59,549 rows in 8.439 seconds including setup. Trial05
A took 4.489 seconds overall, with a 3.104-second slowest page. The successor
streams the same PostgreSQL serialization in pages of up to 1,024 rows.
Native PostgreSQL regressions covered digest parity, missing and excess rows,
and pending acknowledgements. The paged preparation is a source change.
Qualify and release the successor before another live admission. PP31
remains in generated mode with collection OFF.

## November 24, 2026 CST — PP31 published; deployment held on memory

The read-only query gate passed at **192.321 seconds** for all 56 pages and
50 objects, with **47.679 seconds** remaining. Index migration 0012 passed
CI and is packaged in [PP31](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.31).
The installed controller passed its independent identity check, and trial07's
separate hosted roles and policies passed one synthetic Storage and structured
readback plus 20 permission checks. The previous Storage policy hash and
trial05/06 receipt counts matched.

[CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45340382676)
stopped before build or migration at the existing 1 GiB available-memory
floor. The bounded idle firmware-service pause did not clear that floor for
the recovery attempt, so no second workflow dispatched. The service was
restored, the unused permit revoked, and the idle runner removed. A read-only
spot check after restoration measured 1,042,008 KiB available.

The actual PP30 image still runs in generated mode. All five prior trial05/06
generation fingerprints matched, the new index is absent, and trial07 has
no generation or collector session. Production's collector was verified OFF.
Continue only after PP can sustain the existing memory floor. Finish the
collector-off deployment and complete the indexed retained-B audit before
starting the two elapsed live windows.
[Rollout evidence](PLAN/evidence/pp31-trial07-deployment-headroom-hold-2026-11-24.json).

## Retained B verifier timing passed before the trial07 rollout

The exact `65cfda8` query verified trial06 B in **192.321 seconds** with
**47.679 seconds remaining** under the existing 240-second limit. It read
all **50 raw objects / 24,896 raw events** and **56 structured pages /
27,528 rows**. The end-to-end read-only probe used the exact PP30 image
plus the isolated query and audit code. A catalog check confirmed the
full local index is still absent. The index migration passed exact
[Linux CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45335944573)
and is included in [PR #211](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/211),
merged to `preprod` as `90a10bd`. No PP schema change, local removal,
or live activation occurred in the audit.
[Read-only evidence](PLAN/evidence/pp30-trial06-b-optimized-read-only.json).

Qualify the merged release and apply the index through the PP deployment
procedure with the collector off. Verify the exact installed index and
trial07's independent Storage and history scope before activation. The
post-migration read-only check still needs to meet the same timing gate.
The 30-minute collection windows and original per-seal limits stay fixed.

## Trial07 gate — qualify retained B before another live run

The elapsed candidate passed exact Linux CI. Before admission, qualify the
outbox page change on trial06 retained B with 56 structured pages and 50 raw
objects. The first page starts at the generation's own minimum qualifying
outbox ID; the payload query starts at the first selected ID. The additive
`(generation_id, id)` migration covers acknowledged rows as well as pending
ones. Generated PostgreSQL verified that the new query returns the same
ordered rows and hashes across both filters and byte-limited pages.

The PP audit is read-only and will use the existing catalog. It may establish
query-only performance but cannot prove the index's impact on that host.
Keep the 240-second deadline and require at least 30 seconds of measured
headroom before live trial admission. Preserve trial05 and both retained
trial06 generations. Neither the audit nor this code change authorizes any
retirement.

## November 23, 2026 CST — Trial07 uses two elapsed collection windows

The user clarified that a size trigger would shorten the collection window
as traffic varies. Trial07 therefore measures **30 minutes from durable A
collector admission** and **30 minutes from the actual A-to-B switch**. The
clock uses the persisted database timestamps. Log relation size, raw events,
archive objects and structured pages and bytes at seal. Allocation is evidence
for this trial. Existing disk, occupied-slot, and outbox safeguards still hold
when their own conditions are met.

A keeps its archive and exact protected history through verification while B
collects. Repeat for B with fresh A. Each final verification still has 240
seconds, and each seal-to-removal interval still has a 30-minute deadline.
Each removal needs its own separately announced verification window of at
most 295 seconds. The trial07 confirmation already covers both windows.
Fresh A must persist a Polymarket quote before durable OFF. Then finish its
structured drain, seal it, verify its archive and history, and keep its raw
partition attached.

The prior 32 MiB candidate is isolated in draft
[PR #210](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/210).
It was never deployed. Its [exact check](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45304028083)
failed because a new permit test skipped inside a phase that rejects skips.
The elapsed candidate's permit test accepts the existing isolated Linux CI
database and still exercises actual PostgreSQL on a disposable cluster locally.
A fresh read-only PP check confirmed PP30 deployed with collection OFF.
Trial05 A/B and trial06 verified B and terminal A remain attached with their
writers OFF. Trial07 has no generation or writer yet. No production size or retirement policy changes.

## November 23, 2026 CST — Retained B timeout identified on PP

The bounded read-only check stopped in the local page-size query with SQLSTATE
`25P04`. The outbox coverage query took 1.532 seconds, and PostgreSQL canceled
the next query when their transaction reached the unchanged 3.5-second limit.
Zero requests reached Supabase. The larger live verification holds separately
at 54 of 56 pages under the unchanged 240-second gate.

The deployed live controller uses official market windows and rejects a size
override. The size-triggered live rehearsal needs a dedicated PP profile,
a fresh isolated origin and its own verification and removal authority.
Trial05 and trial06 B stay preserved. Both collectors were OFF after this
diagnostic. [Diagnostic evidence](PLAN/evidence/pp30-retained-b-local-transaction-hold-2026-11-23.md).

## Retained B local query timing is ready for a reviewed diagnostic

The local-only diagnostic records the reader, writer, attachment, manifest,
outbox coverage, page-size and payload query phases separately. A canceled
query retains its fixed phase and SQLSTATE without exposing database
credentials, statement text or row payloads. Timing the original two page
queries preserves their existing limits and selection behavior.

Generated PostgreSQL 17 read 500 rows from 27,528 acknowledged records and
validated 50 manifest entries in the same local diagnostic. A forced
cancellation was correctly identified as the page-size statement with
SQLSTATE `57014`. The 29 focused unit and lifecycle tests passed. The
original PP cancellation still has no statement attribution. This change
was qualified offline and did not run on PP or Supabase.
[Isolated qualification](PLAN/evidence/pp30-retained-b-statement-diagnostic-isolated.json).

## November 23, 2026 CST — Trial06 completed both switches; B retirement held

PP30 admitted trial06 at 3:44:09 p.m. CST. The live collector moved from A
to B at 4:15:25 and from B to a distinct fresh A at 5:00:29 on the original
session. Each outgoing slot recorded both required Polymarket markets.
The first observed quotes across six boundaries arrived 64.0–125.2 seconds
after each boundary. Storage switching passed. I7 rollover freshness
remains open.

- **Original A retired.** The independent Supabase verifier matched 39
  raw objects and 42 structured pages in 189.111 seconds while B collected.
  Local removal took 342.177 seconds from seal. Dashboard history and
  deterministic replay matched after physical removal.
- **B held.** The archive worker verified all 50 raw objects and all 27,528
  structured records were acknowledged. The separate mandatory final
  verification completed 54 of 56 structured pages when the 240-second
  operation deadline expired. The one pooled reader connection took
  0.371 seconds to establish. No destruction began, and all 24,896 B raw
  events remain attached.
- **Fresh A wrote live data.** Its Polymarket quote count rose by 32 between
  samples within the B verification interval. At durable OFF, it held
  5,084 raw events including 59 Polymarket quotes and 5,523 acknowledged
  structured records. Fresh A remains unsealed and attached.

Both collectors and both trial06 archive workers were verified OFF. All
structured queues were drained. Trial05's two local fingerprints matched
the predeployment record. Dashboard, prediction history and SSE passed all
85 sampled checks. Dashboard returned HTTP 200 after OFF. B post-removal
history was not performed because B remained attached.

**Next gate:** profile and qualify the larger 56-page workload before
another live attempt. Connection reuse already reduced setup to one
connection. The B hold spent 24.282 seconds on the in-window inventory,
30.482 seconds on raw local comparison, and 13.844 seconds on the final
structured comparison. These are separate measured local spans; nested
cloud timings must not be added together. Target redundant local work
while preserving fresh authenticated comparison for every row, exact
coverage, and the unchanged 240-second operation cap. No further live
attempt or hosted configuration change was started.

[Full trial06 outcome](PLAN/evidence/pp30-trial06-live-result-2026-11-23.json).

A separate read-only retained B first-page diagnostic stopped in local
reconstruction with PostgreSQL `QueryCanceled` after 3.577 seconds.
The attempt made zero hosted page requests. It did not isolate the local
statement or establish an exact-revision timing for Supabase. The next
diagnostic should time the local guards and page query separately before
attributing this hold to hosted SQL. B remained intact.
[Diagnostic evidence](PLAN/evidence/pp30-trial06-retained-b-first-page-hold-2026-11-23.json).

## November 23, 2026 CST — Trial06 A verified and retired while B collected

PP30 admitted trial06 at **3:44:09 p.m. CST**. A switched to B at 4:15:25
on the original collector session after the two required Polymarket
markets. The independent Supabase reader matched all 39 raw objects
(19,018 events) and 42 structured pages (20,874 rows) in **189.111 seconds**
with **50.889 seconds** of headroom. A single physical connection served
42 fresh read-only transactions. The longest page took 3.658 seconds.

B persisted 27 Polymarket quotes between read-only snapshots taken within
the verification interval. The verifier measured 1,554 new B rows while
running. A's local partition was removed at 4:21:07, **342.177 seconds**
after sealing, and its dashboard history and deterministic replay matched
after removal. Trial05's older A and B remain outside this scope.
B is active. Its two full markets, retirement, fresh A and final OFF
checks remain in progress. Production collection stays OFF.

[First retirement evidence](PLAN/evidence/pp30-trial06-a-retired-2026-11-23.json).

## November 23, 2026 CST — PP30 deployed and trial06 ready with collectors OFF

[PR #208](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/208) bound
the attested controller to the release profile. An outdated CI pin was
updated to match the identity workflow. The exact push then timed out in
the shared PostgreSQL lifecycle phase. The existing terminal archive
module now runs in its own bounded CI child, preserving every case and
the overall qualification deadline. The controller bundle stayed identical.
Merged source `ad11d85` passed
[exact-release CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45268743428).

The first PP30 deployment stopped at the existing RAM floor before
consuming its permit. After a bounded, reversible PP firmware-service
pause, the same source and permit passed all 11 generated deployment checks
in [CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45270349587).
The firmware service was restored. Trial05's two partitions, exact raw
and outbox fingerprints, and manifest and checkpoint digests matched
before deploy, after deploy, and at ready-off.

Trial06 has a new empty A and two scoped archive workers ready. The admin
freeze confirmation covers both 295-second windows. At ready-off, both
collectors were disabled and neither window had opened. The planned
admission targets the 3:45 p.m. CST market boundary. Production remains
on `d56b4a7` with collection OFF.

[PP30 readiness evidence](PLAN/evidence/pp30-trial06-ready-off-2026-11-23.json).

## November 23, 2026 CST — Trial06 isolated candidate for live requalification

The retained trial05 readback passed with 65.580 seconds of headroom. Trial06
is the isolated follow-up on the same PP host. It uses a new empty A and
separate authenticated Storage and structured-history identities. The controller
disallows restarting retained trial05. Preparation checks the prior A/B
attachments, exact seal and writer, and protected evidence before creating
the new generation. Trial05 and earlier archives remain available.

[PR #207](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/207)
passed exact candidate CI and merged to `preprod`. The new controller was
installed code-only and passed the dedicated identity workflow. Hosted
trial06 synthetic write and independent authenticated readback passed for
structured data and Storage. All 18 Storage permission checks passed, and
the prior policy fingerprints, object references and receipt counts matched.
PP has restored generated mode and both collectors remain OFF pending the
release. [Qualification evidence](PLAN/evidence/pp30-trial06-cloud-and-controller-2026-11-23.json).

The trial06 retirement verifier requires connection reuse and a fresh read-only
transaction on each page. The 4-second page, 240-second final readback and
30-minute seal limits remain fixed. The operator confirmed both administrative
freeze windows of at most 295 seconds. Each window opens only on its separately
announced, exact sealed-generation authorization. Both collectors are currently
durably OFF. The trial06 live run remains pending.

The live checkpoint requires two Polymarket markets in each outgoing generation,
full raw and structured verification before each partition is removed, Polymarket
persistence on the successor, and historical reads after removal. End with PP
OFF and fresh A preserved. Production collection stays OFF.

## November 23, 2026 CST — Trial05 retained A passes read-only connection reuse

The PP29 retained readback verified all 52 structured pages (25,872 rows)
and all 49 raw objects (24,044 events) in **174.420 seconds** against the
unchanged **240-second** operation cap. The slowest structured readback
was 2.855 seconds under the 4-second page cap. The run left 65.580 seconds
of operation headroom and charged 103 requests including preflight and
44,948,463 logical bytes. Fifty-three read-only transactions used two
physical connections. The exact A seal, both attached partitions and
both empty structured queues matched after the test. Both collectors
remain durably OFF.

The previous live verifier held at 239.641 seconds with 51 completed
pages while B was writing. The observed 65.221-second difference
combines connection reuse and different runtime conditions. This is
retained-workload evidence. It grants no retirement authority and
leaves the trial05 live result unchanged.

The test used the existing PP29 read-only audit and exact scoped
credentials. Two setup failures were corrected before the full timed
workload. The original operation, request and byte caps stayed fixed.
The one-use trial05 scope now contains retained A and B, so the next
live attempt needs a clean isolated scope and its own destructive
verification windows. Use one authenticated reader connection with a
fresh read-only transaction per page in that attempt. Preserve trial05
and the earlier trials, record the actual live margin for both seals,
and prove history following physical retirement.

[Full readback evidence](PLAN/evidence/pp29-trial05-retained-a-reuse-2026-11-23.json).

## November 23, 2026 CST — Trial05 A switched to B, retirement held

PP29 admitted the single trial05 collector at 1:44:09 p.m. CST. The same
session persisted through A's two 15-minute Polymarket markets (1:45–2:00
and 2:00–2:15) and switched to B at 2:15:20. The first observed quote for
the 2:00 market arrived 66.46 seconds after its start. Rollover latency and
continuous collector ownership are separate acceptance results.

A sealed with 24,044 raw events and 25,872 structured acknowledgements.
Its worker verified 49 raw objects. While B persisted new Polymarket
quotes, A's independent final verifier opened the single 295-second
freeze at 2:18:34. The verifier held at 239.641 seconds during structured
readback with 51 of 52 pages completed and 0.359 seconds remaining. The
receipt reports `archive_limit`, 102 requests and 44,947,056 logical bytes.
The inventory identified 52 pages. The readback consumed 138.801 seconds
in the structured phase, including nested connection/query accounting.
The read-only pre-retirement history check replayed original inputs.

A remained attached. PP was durably stopped at about 2:23 p.m. with B
attached, 5,690 raw events and 6,149 structured acknowledgements. Both
outboxes had zero pending records. Production's collector remains OFF at
`d56b4a7`, and both scoped PP workers were stopped. B's complete market
pair, fresh A, the second verification window and post-removal history
were not reached. No partitions were deleted. Trial04 remained outside
trial05's scope.

The observer saw 466 live API samples with zero errors and a maximum of
465.612 ms. All 38 dashboard, prediction-history and SSE checks passed.
The chart had data in 35 of 38 checks. The dashboard still returned
HTTP 200 after stopping PP.

**Next gate:** qualify the existing PP-only option for a single authenticated
reader connection across the entire retained 52-page workload. Keep each
page in its own fresh read-only transaction and preserve the 4-second page,
240-second operation and 30-minute seal limits. The failed run opened 51
physical connections totalling 16.292 seconds. That is an optimization
target, not a measured savings claim. Ten session safety, six accounting
and three canonical-readback tests passed offline. The full retained
workload must show margin before any fresh live attempt. Preserve
mandatory independent readback, references and reader drainage, and leave
trial05's original seal-deadline result recorded as held.

[Sanitized outcome and phase timings](PLAN/evidence/pp29-trial05-retirement-hold-2026-11-23.json).

## November 23, 2026 CST — PP29 trial05 ready with collectors OFF

[PR #205](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/205)
isolated trial05 and carried the PP28 lease watchdog fix forward.
[PR #206](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/206) bound
the verified controller to the PP deployment profile. Source `74f2aa2`
passed [exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45246319676).
[CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45247660239)
deployed `v0.2.0-pp.29` and passed all 11 generated acceptance checks.
The temporary deployment runner deregistered, and PP firmware service
settings were restored and reverified.

Trial05's restricted Supabase writer and independent reader passed exact
synthetic structured and private-object readback and cross-origin denial
checks. Trial04's 659 local raw rows and 705 acknowledged outbox rows
matched their before/after fingerprints. Its 706 hosted receipts and
revisions were preserved. Both trial03 partitions remain attached.

PP is in `ready_off` with an unused A, zero trial05 local raw and outbox
rows, and both scoped workers running idle. Production's collector was
independently verified OFF at `d56b4a7` and will stay OFF. The remaining
admission prerequisite is trial05's confirmation that administrators and
privileged automation will leave each sealed generation's Supabase objects,
history and access policies untouched during its announced verification
and retirement window. Neither window has opened.

After confirmation, start PP ahead of a Polymarket boundary. Require two
complete 15-minute markets in A and then in B. Count each sealed generation
as passed only after its authenticated Supabase verification, local
retirement within 30 minutes while the successor continues collecting, and
post-retirement dashboard history checks. End with PP durably OFF and drain
the final fresh A without removing it.

[Sanitized readiness evidence](PLAN/evidence/pp29-trial05-ready-off-2026-11-23.json).

## November 23, 2026 CST — Trial05 isolated scope and production collector off

Production's collector was explicitly disabled at the approved service fence.
The deployed production source remains `d56b4a7`. The operator verified both
collector flags were false. Production collection is to stay OFF after the
rehearsal, pending the separately reviewed PostgreSQL cutover.

Trial05 uses a new origin with distinct structured SQL and private Storage
principals. Its candidate inherits the PP28 lease watchdog fix. Local
preparation checks the exact stopped trial04 writer, attached A, preparation
and admission checkpoints, 659 raw row identities and hashes, and all 705
acknowledged outbox entries. It binds that evidence to trial05 and makes no
changes to trial04. Retained04 is excluded from new collector entry and ON.

Generated PostgreSQL 17 tests passed trial05 A → B → fresh A, both fresh
readback and independent successor-write retirement checks, and trial04
isolation. Hosted preflight found 12 RLS history tables, a private raw bucket,
706 retained trial04 receipts and revision payloads, and zero trial05 roles
or Auth users. Hosted identities and verification remain pending. PP remains
in generated mode with its live collector off.

## November 23, 2026 CST — PP28 live preflight found no unused trial scope

The temporary production fence was authorized for a fresh PP28 run. The
read-only PP preflight stopped before installing it. The deployed controller
allows trial04 as its only writable qualified trial scope. The earlier trial
scopes are retained or already populated. Trial04's writer is OFF at epoch 3,
with its prior admission recorded, 659 raw events and 705 outbox records
retained. Its preparation checkpoint belongs to PP27 source `17ba31e`.
PP28's preparation requires an unused epoch-1 A, no event or outbox
rows, and a checkpoint bound to its exact source. Its independent cloud
reader and writer proofs also bind the exact source, image and anchor.

A fresh rehearsal requires an isolated trial scope that preserves trial04.
Both collectors' configuration and the Supabase policies stayed as found.
PP remained in generated mode with zero enabled live writers. No rehearsal
authority was issued, and neither verification window or deletion ran.

## November 23, 2026 CST — PP28 deployed and validated in generated mode

[PR #204](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/204) merged
into `preprod` as `88da36a`. The exact
[merge CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45238401404)
and [release publication](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45239533391)
passed. [CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45240092424)
deployed `v0.2.0-pp.28` and passed all 11 generated acceptance checks.
The deployed API image was independently matched to the CD record, and the
private dashboard returned HTTP 200. The deploy permit was consumed and
the temporary private runner deregistered.

The exact PP27 transition returned to generated mode before deployment.
PostgreSQL preserved trial04 A with 659 raw events, 705 structured
acknowledgements and zero pending records. Both trial03 partitions remain
attached and verified. No live PP writers are enabled.

**Fresh live rehearsal is held before ON.** Production remains on
`d56b4a7` with its original collector configuration. Read-only checks before
and after deployment confirmed it is enabled and stopped by its legacy
storage guard. The current plan requires durable sole ownership for PP
collection. Neither the production configuration nor `main` changed.
Live A → B → fresh A, independent Supabase verification and timely
physical retirement are still open. Both verification windows are unopened.

[Sanitized deployment and preservation evidence](PLAN/evidence/pp28-deployment-2026-11-23.json).

## November 20, 2026 CST — PP27 deployed; fresh trial04 ready with collection off

[PR #202](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/202) and
[PR #203](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/203) merged.
The PP27 release binds exact preprod source `17ba31e`, exact push CI
`44869270426`, verified controller `486ad278` and the existing PP VM.
Trial04's fresh SQL and Storage identities passed exact authenticated
synthetic readback and denial checks against the older scopes. Existing
policy, grant, role and receipt/revision fingerprints matched.

The first CD attempt `44869823304` held before migration on the 1 GiB
memory floor and left its permit unused. The reviewed, temporary pause of
idle fwupd yielded passing memory samples for one retry. [CD retry
`44870088476`](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44870088476)
passed generated acceptance with the guards unchanged. fwupd was restored
and persistent enablement was unchanged. PostgreSQL was preserved.

The source/image-bound trial04 proofs were installed and ENTER returned
`PP_LIVE_READY_OFF`. A is empty and there is no collector session or lease.
Both recurring workers are ready with retirement off. The private dashboard
and SSE respond and the empty, OFF profile reports missing live feeds.
A read-only snapshot after deployment and ENTER matched both attached
trial03 partitions and their stopped writer. Production was not changed.

Final retirement uses the qualified indexed receipt lookup and fresh
connections. The existing recurring writer's separate connection reuse
remains enabled. Do not start the new live rehearsal until the two fresh
trial04 administrator mutation-free windows can be honored. Trial03's
completed/expired windows do not carry over. When ready, establish the
production collector fence and use a single finite quarter-aligned session.
Live A → B → fresh A and both timely retirements remain unproven.

[Sanitized PP27 deployment and ready-OFF evidence](PLAN/evidence/pp27-trial04-ready-off-2026-11-20.json).

## November 20, 2026 CST — Indexed fix merged; fresh PP rehearsal preparation

PR #201's existing-fixture CI failure was caused by a captured default origin.
Resolving the default at call time passed the exact PostgreSQL 17 regression.
The PR merged as `c278be7` and [merge CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44865255705) passed.

Independent readback of trial03 B verified 25 raw objects (12,301 rows) and
13,210 structured rows across 27 pages in 97.899 seconds. The slowest page
was 2.627 seconds, using the existing receipt index and fresh connections.
PP then returned to its generated-data profile with the collector and cloud
workers off, keeping PostgreSQL in place. Before/after snapshots match for
both retained partitions and the writer record. The prior live trial
remains failed at retirement.

The separate trial04 scope uses the same PP VM and a fresh A anchor.
Its admission preserves both retained trial03 partitions. The collector will
run only after exact Linux CI, controller qualification, explicit cloud
role/policy checks, generated/OFF deployment proof and the production
collector fence. The retirement verifier uses the index with fresh connections.
Per-leg windows, fresh readback and retirement checks remain required.

[Retained B readback and host preservation](PLAN/evidence/pp26-retained-b-independent-readback-2026-11-20.json).

## November 20, 2026 — PP26 A read-only timeout reproduced and indexed readback passed

The retained A audit used reader-only credentials, with both PP partitions
attached and every collector off. The original rank lookup and fresh connection
per page passed all 50 raw comparisons, then failed on the first structured page.
The client recorded `history_projections` and the hosted PostgreSQL log reported
`25P04` (transaction timeout) at 20:54:16.213 UTC. The latest-receipt rank lookup
had consumed 2.435 seconds on that page. This establishes the diagnostic
failure, independently of the missing details from the original live attempt.

Changing only the receipt lookup to the existing checked index passed all
50 objects and 26,480 structured records across 53 pages. Total measured work
was 212.801 seconds, the slowest structured page was 3.264 seconds and the
slowest indexed latest-receipt lookup was 0.129 seconds. The 240-second operation
and four-second page limits stayed in force. Local wait samples reported no
lock wait during either run. The read-only audit does not exercise concurrent
opposite-slot writes, permit issuance or partition removal.

The indexed query with a reused connection failed on structured page four
at 4.650 seconds. The longest exact-revision span reached 3.217 seconds and
the final error surfaced at connection release. A single comparison does
not isolate reuse as the cause. The selected live verifier candidate keeps
fresh connections and exposes an explicit PP trial-only indexed lookup using
the existing checked index and exact receipt comparisons. A fresh database
snapshot confirmed both trial03 partitions remain attached and verified,
with unchanged row counts and a durably stopped collector.
A fresh live rehearsal must preserve trial03 and qualify its own independently
scoped writer, reader, release and retirement authority. Production and both
retained trial03 partitions were untouched by these audits.

[Sanitized timing and query-wait evidence](PLAN/evidence/pp26-retained-a-diagnostic-2026-11-20.json).

## November 20, 2026 — PP26 B archived during recovery; live retirement still open

With PP's collector durably off, the exact Linux CI-passed B recovery helper
sealed B at **19:00:04 UTC**. All **12,301 raw records** verified in **25
Supabase Storage objects** at **19:01:07 UTC**, 63.36 seconds after seal.
All **13,210 structured records** remained acknowledged with zero pending.
The archive worker was stopped and a fresh database check confirmed A and B
both verified, still attached and never retired. The collector remained off,
with no active session or lease. This was maintenance of the stopped trial,
so the live B → fresh A handoff and retirement deadline remain unproven.

The retirement command now preserves the failure phase, sanitized timings,
budget use and SQLSTATE when present. The original failure remains unknown.
For the next read-only verifier run, correlate phase evidence with PP
PostgreSQL wait samples and Supabase query and connection metrics. Keep
timing and wait data separate from row payloads or credentials.

[Sanitized recovery evidence](PLAN/evidence/pp26-retained-b-archive-2026-11-20.json)
and [exact Linux CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44797052857).

## November 20, 2026 — PP26 A→B/archive passed; retirement failed, recovery in progress

The recovery candidate adds a B-only seal operation pinned to the failed
trial, observed counts and durable OFF state. Seven focused PostgreSQL
tests passed locally, including a generated fixture at the observed raw
and structured row counts. The candidate also preserves the verifier's
failure stage and timing on future attempts. This does not reconstruct
the original failure. Linux CI and the PP B archive remain pending.

A switched to B at **18:15:07.207508 UTC**, with the original collector session
still running. A covered both complete official markets and sealed **24,649 raw
records**. All **50 raw archive objects** verified by **18:17:00.381174 UTC**
(113.174 seconds after seal); all **26,480 structured records** were acknowledged.
Supported retained-A history and original-input deterministic replay passed.

The first read-only inventory launcher failed at its 12-second supervisor; Docker
exit 137 and an empty-output parsing bug were recorded. A reviewed, six-test
correction aligned inventory supervision with the already-selected 240-second
verifier budget, without changing final retirement limits. Inventory then passed
in **19.882 seconds**, examining all 53 structured pages; this does not itself
authorize retirement.

The first announced final-verification window was **18:25:44–18:30:39 UTC**.
The retirement attempt returned a native nonzero result after about 249 seconds;
the wrapper discarded its detailed HOLD because the native response lacked the
expected `stage` field. The exact failure reason/phase remains **unproven**.
A fresh database check confirmed A remains verified, attached and not retired.
**No DROP occurred. The window is consumed; no blind retry is authorized.**

Root explicitly stopped PP after this failure. At **18:31:37 UTC** durable OFF
was verified with NULL session and lease. B retained **12,301 raw records**, with
**13,210 structured acknowledgements and zero pending**. Both recurring workers
were stopped. Production's prior service setting was restored: same legacy
revision, enabled but storage-guard-held collector. No production data changed.

Next work is diagnostic preservation and a narrowly qualified failed-trial03 B
sealing/archive path; the existing final-A helper cannot accept this failed chain.
B raw is not yet archived. Both partitions remain local. No B→fresh A, retirement,
or complete freshness PASS is claimed. Coinbase source-age excursions were kept
separate from Polymarket continuity. Phase1.75/I7 remain open.

[Sanitized outcome and recovery evidence](PLAN/evidence/pp26-live-retirement-hold-2026-11-20.json).

## November 20, 2026 — PP26 live rehearsal admitted; rotation not yet proven

Actual PP admission succeeded at **17:44:08.840017 UTC** on deployed `08ea1b9`.
Trial03 uses the same initial A `15a239c9-2f9b-4bdc-bd89-7cd1e2812f45` and
session `142a0c69-147d-4b90-8483-ac6d9773e7f9`; its unchanged lease expires
**19:34:08.840017 UTC**. Production is temporarily collector-fenced/read-only;
restore its prior setting only after independently confirmed PP durable OFF.

Polymarket crossed the 17:45 market boundary without stopping the session:
discovery at +11.0 seconds, first official quote receipt at +22.252 seconds.
The supported dashboard/history/chart/SSE checks advance. Coinbase source-age
excursions exceeded 30 seconds while Polymarket continued; forecasts correctly
abstained with `reference_price_not_fresh`. This is not a full freshness PASS.
A separately coordinated 500-row local history query returned in 0.816 seconds.

At this in-progress checkpoint A remains collecting, with no retirement yet.
A's two full official markets are 17:45–18:00 and 18:00–18:15. B must likewise
cover two full official markets: quarter alignment can make its elapsed duration
longer than 30 minutes. Each retirement deadline remains actual seal +30 minutes.
Root owns each announced final verification window, exact retirement, history
parity, final OFF/drain and production-fence restoration. No cache purge is needed.

[Sanitized admission/observation evidence](PLAN/evidence/pp26-live-admission-2026-11-20.json).

## November 20, 2026 — PP26 deployed; existing trial03 proofs rebound

PP26 `v0.2.0-pp.26` is deployed in PP: source `08ea1b9`, image
`sha256:6044c859…`, generated-only CD `44783463740` **PASS**. Exact merge-source
CI `44782153188` and publication `44783320663` passed. PRs #199 and #200 are
merged. This supersedes the earlier pending-deployment/rebind notes below.

The CI history remains explicit: profile source `579fea9` passed exact push
`44780471640`; PR run `44780508098` attempt 1 failed a dashboard Node subprocess
at its existing 10-second timeout. Its cause remains unproven. One failed-jobs-only
rerun, attempt 2, passed; the original failure is preserved and no timeout was raised.

The completed local authority rebind preserves trial03 origin
`pp-live-pp-trial-20261119-03`, initial A `15a239c9-2f9b-4bdc-bd89-7cd1e2812f45`,
and cloud qualification source `413aac3`. Both pure proof byte hashes are unchanged;
the original PP25 bytes remain in the dated root backup. The authorities now bind
the actual PP26 source/image and installed controller `895d252f…`. Rebinding
creates no collector authority. Read-only cloud inventory still contains only the
known synthetic fixture: one receipt, one revision payload and one 210-byte object;
that catalog check did not repeat authenticated object readback.

At this checkpoint, no collector ON or live-trial success is recorded. Next are
actual LIVE_READY_OFF, a fresh production fence and finite ON authorization/admission,
then two complete official 15-minute markets per leg. A → B → fresh A archive,
both physical retirements, and independent before/after historical readback parity
remain unproven. [Sanitized deployment/rebind evidence](PLAN/evidence/pp26-deployment-rebind-2026-11-20.json).

## November 20, 2026 — PP26 controller identity verified

PR #199 merged as `e16d7b8` after exact-source and PR Linux CI passed
(`44778846799`, `44778892704`). The installed controller `895d252f…`
passed dedicated identity workflow `44780241320`, with `database_changed=false`.
This profile binds that observed installation; it does not start collection.
PP remains on the PP25 generated application, with live collection OFF.
Next: exact profile CI and merge, publish/deploy PP26, then rebind existing
trial03 proofs and perform the authorized live rehearsal. No new cloud roles,
credentials or trial data are created by this profile change. Production is
unchanged. A → B → fresh A archive/retirement acceptance remains unproven.

## November 20, 2026 — cache audit and release reconciliation

PR #198 merged into `preprod` as `4a2112c`. Its source and PR CI passed;
the subsequent merge CI `44744191572` failed four Docker Compose configuration
renderings at their existing 5/10-second deadlines. No production or PP release
is qualified by that failed run. Diagnosis is in progress; do not rerun blindly
or weaken application latency gates.

The cache audit found 52.38 GiB free disk and approximately 1.23 MB of reclaimable
build cache. No cache purge or database deletion was performed. The relevant
entry failure was the available-memory prerequisite while applications were
still running, addressed by #198's reviewed quiesce-before-headroom sequencing.
A fresh read-only reconciliation confirms PP25 source `2ea5b03`, controller
`16f7e3ec`, generated-restored state, and healthy PostgreSQL/API with the four
application services running. Trial03 collection has not been started.

PP26 preparation additionally found a crash window after replacing both cloud
release bindings but before recording completion. The implemented pending-update guard blocks ENTER/ON until the binding
transaction completes while preserving OFF, recovery and read-only proof checks. The offline rebinder keeps both original proofs unchanged,
checks all writers/sessions/leases are off and all trial03 records are absent,
and retains exact predecessor bindings. No rebinding or PP26 installation has
occurred. The test-only Compose renderer now terminates its entire owned process
group on timeout and reports sanitized version/timing diagnostics; the original
5/10-second limits remain unchanged, with no automatic retry. The specific
GitHub runner hang remains unexplained. Next: exact successor CI, then PP26.
Local qualification: 294 deployment-control tests ran successfully (14 platform
skips), 56 CI-control tests passed, and 44 offline operations tests passed,
including crash-after-both-replacements against the actual admission guard.
The live A → B → fresh A archive/retirement acceptance remains unproven.

## November 20, 2026 — PP25 recovered; permanent transition sequencing fix

PP25 generated deployment passed. Two live-ready entry attempts held before
collector ON. A complete read-only check isolated the host memory prerequisite:
1,072,451,584 bytes available,1.23MiB below the unchanged1GiB threshold; profile,
PostgreSQL,filesystem,exact runtime and API/operator checks passed.

The temporary firmware maintenance has been restored (earlier unconfirmed
restoration remains evidence). Exact reviewed application-only quiescence then
allowed the installed controller's normal LEAVE to pass: generated dashboard/API
restored, all collectors OFF, PostgreSQL not recreated. No production fence or
live observer started. The original failed entries remain failures.

The code candidate validates host identity,disk,owned runtime and durable OFF,
then stops/proves the owned applications quiescent before checking the **same**
1GiB RAM/10GiB disk startup prerequisite. Ordinary deployment admission is
unchanged. Recovery is performed once with its existing fresh180-second budget;
pre-mutation failures never call OFF/stop/recreate. Fixed original failure phase
and code are retained independently of recovery status. No guard is lowered.

Local validation:284 deployment-control tests passed (14 platform skips),56
CI controls passed; independent review covered the mutation boundary. Exact
successor Linux CI and controller release remain required. A→B→freshA with
live verified retirement and history remains unproven; Phase1.75/I7 OPEN.

[Recovery evidence](PLAN/evidence/pp25-quiescent-recovery-2026-11-20.json).

## November 20, 2026, 4:04 a.m. CST — PP25 deployed; live entry recovery pending

PRs #196/#197 merged into `preprod`; source `2ea5b03` passed exact merge
CI44667808289. Publication44668599488 and CD44668724097 passed for
`v0.2.0-pp.25`. Actual image is `sha256:5ac2350c2cf6a25b76ae308c593088d02696c870698dee3b9ae79e91d513ceec`.
API/SSE/operator/schema/migration/generated-data checks passed. This is
**generated-only deployment acceptance**, not live rotation acceptance.

Fresh trial03 proofs bound initial A `15a239c9-2f9b-4bdc-bd89-7cd1e2812f45`,
but ENTER failed before ON. Its authority was consumed and the transition
journal is `recovery_unproven`. A subsequent read-only check reproduced
`insufficient_host_headroom`; the original generic receipt does not establish
its exact initial failing stage. No live observer or production fence started.

After a session time gap, fresh memory inventory at10:03:42UTC showed
1,098,579,968 bytes available against the unchanged1,073,741,824-byte guard.
Idle fwupd used about38–43MiB. A bounded temporary pause/recovery is under
review, not yet applied. No cache purge, guard increase or database recreation.
Do not reuse expired authority or stale measurements. A→B→freshA with concurrent
verified retirement and dashboard history remains unproven; Phase1.75/I7 OPEN.

[Exact deployment and hold evidence](PLAN/evidence/pp25-deployment-entry-hold-2026-11-20.json).

## November 19, 2026, evening CST — PP25 controller identity qualified

Controller `16f7e3ec…` was installed from exact-CI-qualified `bd842fc` without
creating authority or changing PostgreSQL. Dedicated identity workflow
44666918397 passed at `6f53f5d`; this profile binds its observed result.
Trial03 host credentials were confirmed absent by a metadata-only check and
then staged create-only (10 files), without starting collection or cloud writes.
Existing trial03 Supabase qualification remains attributed to source `413aac3`;
no roles or objects were recreated. PP25 application publication/deployment and
live A → B → fresh A acceptance remain next. Production is unchanged.

[Observed identity](PLAN/evidence/pp-controller-identity-2026-11-20-16f7e3ec.json).

## November 19, 2026, evening CST — PP25 preparation and preserved recovery failure

PR #196 merged into `preprod` as `6f53f5d`. Exact source `bd842fc` passed
push CI44665494143 and PR CI44665501868. It qualifies bounded operator startup
readiness and Coinbase candle transport degradation without converting missing
reference data into fresh forecasts. Production is unchanged; no new live trial
or retirement has occurred.

A read-only cache audit found 52.38 GiB filesystem free and 1,189 MiB available
RAM with the candidate stopped; only 1.229 MB build cache was reclaimable.
Nothing was purged. The first exact-candidate availability restoration safely
stopped again: failed-CD recovery had set restart policy `no`, while the runtime
validator requires `unless-stopped`. The successor restores that policy only for
the four recorded generated/OFF candidate IDs and fences/stops them on failure;
13 offline fault tests and independent review passed. This restoration cannot
turn the original failed CD into PASS. The corrected attempt restored generated/OFF
API and operator availability with PostgreSQL unchanged.

[Preserved restoration/cache evidence](PLAN/evidence/pp24-restoration-hold-2026-11-20.json).

# BTC Intelligence: live plan and status

Updated October 2, 2026. This is the short progress tracker. [STRATEGIC_PLAN.md](STRATEGIC_PLAN.md) holds the architecture and longer roadmap. [PLAN_CROSSWALK.md](PLAN_CROSSWALK.md) maps every phase of the original handoff to current implementation; the original documents remain unchanged.

## Goal

Build a local, read-only analysis system for Polymarket US BTC Up/Down markets. The current implementation focuses on 15-minute markets. Save source data, calculate reproducible signals, make measured forecasts, and compare them with confirmed outcomes. Add 1-hour support after the 15-minute path is reliable. Trading execution is deferred.

## Progress

- [ ] PP24 smoke held on operator startup; database preserved, collector neverON. Bounded readiness and transient Coinbase candle isolation fixes locally tested; exact CI/deployment/live proof pending. [Evidence](PLAN/evidence/pp24-operator-readiness-failure-2026-11-20.json).

- [x] PR194 exact CI and dedicated new-controller identity44662010928 PASS; old PP profile restored, no DB restart/cache purge/guard change. Fresh live acceptance still OPEN.

- [x] Failed PP23 A archived and independently verified with collection OFF: 18,930 raw / 20,362 structured; all retained locally. [Evidence](PLAN/evidence/pp23-failed-a-archive-2026-11-20.json).
- [ ] Fresh Polymarket-priority trial03: reconnect regression passed, new scope locally tested; exact Linux CI, old-profile recovery, deployment and both live retirements remain open.

- [ ] **PP23 live continuity failed before first A seal.** Source `f964c93`;
  Coinbase WebSocket failure stopped collection at 7:38:52 p.m. CST November 19.
  A retains18,930raw /20,362structuredACK /zero pending; no raw archive or deletion.
  Durable OFF and temporary service restoration confirmed. Reconnect cause/fix,
  failed-initial-A archival and fresh full A→B→A proof remain open.
  [Evidence](PLAN/evidence/pp23-live-stop-2026-11-20.json).

- [ ] **PP23 fresh two-leg live qualification (deployed, OFF readiness passed).**
  Source `f964c93`, merge CI 44647163600, publication 44647852318 and CD
  44648041989 PASS. Exact trial02 reached `PP_LIVE_READY_OFF`; both cloud
  workers started. Live ON, two-market A → B → fresh A and concurrent retirement
  acceptance remain pending. The unchanged 1 GiB headroom guard held an earlier
  instrumented entry; a reviewed idle `fwupd` pause has a 120-minute automatic
  restore plus pending explicit cleanup. Production API collection is temporarily
  OFF/process-fenced; its prior configuration restoration remains pending after
  PP final drain/readback. No production database change.
  [Readiness evidence](PLAN/PP23_DEPLOYMENT_READY_OFF_2026-11-20.md).

- [x] **PP22 retained-data drain and archive before another live trial.**
  All 4,888 pending records freshly verified/ACKed in 126.359 s (38.683/s).
  Initial A sealed with collector OFF; 5,241 raw rows archived in 11 objects.
  Independent readback passed all objects and 5,651 structured rows; pending
  zero. No deletion, new live trial or production change. Exact drain/helper
  CI passed; recurring runtime release and fresh admission remain open.
  [Evidence](PLAN/evidence/pp22-retained-drain-archive-2026-11-19.json).

- [x] **PP21 old A/B Supabase drain.** Old A remained verified with 57
  private Storage objects covering 28,411 raw rows. Sealed old B with the
  collector durably OFF and archived its 9,784 raw rows as 20 authenticated
  objects. Independent B readback matched all 20 objects and 10,971 structured
  rows in 82.914 seconds. Supabase receipt and revision counts match across both
  generations (42,133 each). Before/after A/B raw and outbox fingerprints match
  and pending rows are zero. Both partitions remain attached. The first
  profile-entry attempt held and the installed leave procedure restored the
  healthy generated profile. The drain used disposable, digest-bound workers
  on the pinned PP21 image and left the services in generated mode.
  [Evidence](PLAN/evidence/pp21-historical-drain-2026-11-19.json) ·
  [Seal source CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44610742055)

- [ ] **Fresh PP trial origin.** Source scope is
  `pp-live-pp-trial-20261119-01` in the existing PP database. Isolated native
  tests pass both directions of the shared collector fence, preserve the old
  origin, and verify exact trial retirement with its separate 30-minute
  windows. The old A/B drain grants no deletion or fresh-trial authority.
  Hosted setup created exact trial-only SQL writer/reader logins and two
  Storage Auth identities. The bounded fixtures proved one exact structured
  receipt/revision and one 210-byte private archive object, with independent
  reader readback and denied reader writes and foreign-origin access. Ten
  private files were staged on PP without activating a collector or replacing
  legacy credentials. The live profile must qualify both workers and the
  independent reader, deploy the exact release, prepare the initial A and
  verify the production fence before collection starts. PP22 source
  `0c86b47` passed exact CI and generated-mode deployment. The installed
  controller passed the dedicated identity check. The exact trial initial A
  was created empty with collection OFF, and both scoped cloud workers passed
  host readiness. Live rollover, two deadline-bound retirements, history after
  removal and the final fresh-A drain remain open.
  [Exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44623771290) ·
  [PP22 deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44624765516)
  [Trial scope](PLAN/PP_TRIAL_CLOUD_ORIGIN_2026-11-19.md) ·
  [Hosted qualification and PP staging](PLAN/evidence/pp-trial-cloud-setup-2026-11-19.json)

- [ ] **PP22 live rehearsal held before the storage switch.** Collection
  advanced across the 22:15 UTC Polymarket boundary. PostgreSQL persisted 333
  Coinbase events during the discovery gap. The dashboard paused the displayed
  Coinbase price during that same gap. The structured worker stopped after
  Supabase committed a 50-row page. A 25-row fallback also hit its deadline
  and processed about 3.8 rows/s against 13.6 incoming rows/s. PP stopped
  before the queue guard. A retained 5,241 raw rows and 4,888 pending
  structured records. All 763 hosted receipts and revisions matched local
  acknowledgements after exact readback. No seal, B, raw upload or retirement
  occurred. Production's original service setting was restored. Qualify
  fewer remote transaction round trips and sustainable sync before a new
  live attempt.
  [Live evidence](PLAN/evidence/pp22-live-initial-a-hold-2026-11-19.json)
  The exact-CI batching candidate returned the same 25 receipts/revisions in
  3.784 s in a classified read-only PP comparison; the released code's read
  held at 4.369 s. Sustained put, readback and local ACK remain unqualified.
  [Comparison](PLAN/evidence/pp22-structured-readback-comparison-2026-11-19.json)
  A bounded test of that candidate against the retained backlog with collection
  OFF held on the first 50-row import at 4.112 s. The hosted writer log records
  transaction timeout `25P04` during the revision SELECT. Supabase reports zero
  committed rows for that page. Local counts remain 4,888 pending and 763
  acknowledged, with all 5,241 raw rows attached. The 13.6 records/s gate failed.
  [Offline qualification](PLAN/evidence/pp22-offline-sync-qualification-2026-11-19.json)

- [ ] **Paired SSE and Realtime latency.** Three local runs matched all 180
  generated tick IDs and prices. Local Realtime median was 66–90 ms and the
  app's 250 ms SSE path had a 122–137 ms median. The paired median favored
  Realtime locally by 37–55 ms, while Realtime arrived later on 52 of 180
  ticks. Actual PP replay awaits the release owner's rehearsal ON receipt.
  [Methods and limits](PLAN/SUPABASE_ISOLATED_CAPABILITY_LAB_2026-11-19.md)

- [x] **Isolated Supabase capability lab.** Generated local tests covered
  REST/RPC and role policies, GraphQL, private Storage, the Edge runtime,
  webhook transport, Cron, Queues, Realtime, vectors and PostgreSQL telemetry.
  Independent native tests measured RPC round trips and reproduced exact
  research features after an A/B restore. The local WAL/analytics trial
  preserved the immutable evidence and demonstrated duplicate delivery.
  The combined Cron and Queue probe published the existing audit telemetry
  after a forced rollback and retry, deduplicated job delivery, and reported
  missing evidence as unknown. The scheduler probe now distinguishes fresh
  stopped collectors from stale or missing resource observations. A live
  report bridge and hosted Pipelines and Analytics Buckets still need
  separate qualification.
  [Lab findings and PP decisions](PLAN/SUPABASE_ISOLATED_CAPABILITY_LAB_2026-11-19.md)

- [x] **PP21 retained-A read-only verifier — bounded diagnostic passed.**
  Exact qualified canonical-byte transport verified all 57 raw objects / 28,411
  rows and 63 structured pages / 31,162 rows. Core elapsed 214.390169 s under
  240 s, with 25.609910 s remaining; attached-container interval 219.458 s.
  Retained before/after fingerprints matched. This is a diagnostic result;
  regular PP21 deployment/collection state is unchanged, and the expired
  original trial and local retirement remain unqualified.
  [Exact receipt, source binding and limits](PLAN/PP21_CANONICAL_RETAINED_AUDIT_2026-11-19.md)

- [ ] **PP raw archive restore and readback evidence — tools qualified on generated data.**
  A disposable PostgreSQL 17 reader exported the complete generated catalog.
  The offline verifier recovered **57 objects and 28,411 generated rows** from a
  separate staged copy with the primary path unavailable, then rejected a
  missing final object. The audit timing CLI distinguishes verified progress
  from attempts and preserves the actual PP20 hold at 239.608 seconds after
  57 raw objects and 62 of 63 structured pages. The exact first page passed in
  2.729 seconds. An actual independent PP backup destination and restore, a
  complete retained-A readback, and any local retirement remain open with the
  release owner. [Drill and commands](PLAN/PP_RAW_RECOVERY_DRILL_2026-11-19.md)
  On December 2, all 11 offline verifier tests and all eight disposable PG17
  exporter tests passed. The retained-A source evidence identifies the generation,
  57 objects and 28,411 rows. The independent destination, destination object
  versions and a separately recorded SHA-256 of the exact exported inventory are
  still unverified. An authenticated read from the source archive cannot establish
  this restore milestone.

- [ ] **PP A/B retirement and deterministic dashboard history.** The
  [five-step master plan](PLAN/INTELLIGENCE_REBUILD_PLAN.md) now binds the actual
  legacy FastAPI and SQLite contracts, PP release recovery, both rotations, and
  deterministic history parity across retirement. The full-schema raw cursor
  study preserved exact hashes and reduced the generated 57-page sweep from
  4.613 s to 0.761 s. The fixture measured about 4% more bulk-insert time
  and 15% more WAL with the index. PP21 passed normal deployment and the
  independent retention snapshot with both generations intact. The release
  team is checking the live-ingest outcome envelope against the point-in-time
  prototype. Actual PP query plans, live write overhead,
  full retained-A verification and multi-generation deterministic parity
  remain to be verified.
  [Local query study](PLAN/PP_LOCAL_RETENTION_QUERY_STUDY_2026-11-19.md)

Documentation update October 7: [PROGRESS_SUMMARY.md](PROGRESS_SUMMARY.md) summarizes completed work, recorded validation, partial features, and remaining gaps. Reviewed against this checklist and commit history; no new live verification or implementation milestone is claimed.

- [x] **Milestone 1 — Data access and SQLite collector.** Discover the active 15-minute market and exact target, store Polymarket observations and Coinbase candles, join mid-session, reconcile delayed outcomes. Tests passed; pushed as `05ce7f4`.
- [x] **Milestone 2 — Live BTC streaming.** Save Coinbase ticker events with source times and deduplication; reconnect with backoff; keep public Polymarket REST discovery and settlement checks. A 25-second live test saved 102 ticker events; 16 tests passed; pushed as `e9fdd73`.
- [x] **Milestone 3 — Deterministic features.** Versioned 15-minute snapshots store exact target distance, remaining seconds, 1/5/15-minute returns, 15-minute realized volatility, 5/15-minute volume, source evidence, freshness and missing flags. Recent completed Coinbase candles refresh in one bounded request about once per minute; a one-minute lag is labeled. Live runs stored consecutive complete snapshots and verified the candle first-seen migration; 24 tests passed.
- [x] **Milestone 4 — Baseline forecasts and evaluation.** An untrained, versioned probability proxy saves live forecasts or abstentions against feature snapshots. The report evaluates one forecast per confirmed 15-minute market at T-10m, T-5m and T-1m, with Brier score, log loss, calibration counts, a 50/50 reference, and chronological splits after 30 distinct markets. A live rollover paired T-5m and T-1m forecasts with one confirmed DOWN outcome; 30 tests passed. This verifies the pipeline, not predictive skill.
- [ ] **Milestone 5 — More history and signals.** **In progress.** Coinbase's 30-day candle backfill stored 43,200/43,200 completed minutes. The 30-day Polymarket US scan completed 90/90 eight-hour chunks: 795/2,880 expected 15-minute intervals had resolved markets, with 12,694 stored book-derived display-price points. The earliest returned market starts September 22 at 15:15 UTC; 2,065 expected intervals precede it, and 20 gaps occur after it. Three transient price-history failures were retried successfully; the checkpoint now reports zero request failures. Timestamp-safe matching selects one live snapshot per prior resolved market and links the observation that established its known outcome. The October 1 retrospective prior-case comparison has 29/29/28 paired markets at T-10m/T-5m/T-1m; on the same pairs its Brier scores are worse than the saved price baseline (0.253 vs 0.213, 0.222 vs 0.148, 0.210 vs 0.003). This proxy was never issued live, and none of its checkpoints reaches 30 paired markets. Next: characterize the 20 within-range historical gaps and improve or discard the case signal based on later evidence. Full historical order books and trades are not represented by display-price history.
- [ ] **Milestone 6 — News and OpenAI.** **News ingestion started.** A read-only CoinDesk RSS collector stores headlines, links, categories, publisher publication times, and local first-seen times. The six-hour bounded poll has finished; it checked every ten minutes while running. The saved data has nine BTC-tagged headlines, but only one was first seen within an hour of publication; median publication-to-first-seen delay is about 17.3 hours. Availability alone is not evidence of a timely signal. Next: improve source freshness and coverage before testing news contribution. OpenAI calls remain deferred pending configured API access and a spending limit.
- [ ] **Milestone 7 — Text and traversal memory.** **In progress.** FTS5 headline search is built. Typed SQLite links now trace a prediction to its snapshot and retrospectively eligible news/prior cases, with source IDs and availability times. These links explicitly do not mean the baseline model used the context. Next: connect real analysis outputs and evaluate whether retrieved evidence adds value.
- [ ] **Milestone 8 — Dashboard and 1-hour expansion.** **Read-only local dashboard started; one-hour work deferred.** It displays the active 15-minute market, latest saved Coinbase stream tick separately from the Coinbase price used by the saved forecast, a 15-minute Coinbase price chart with the Polymarket target as a labeled blue dotted line, snapshot and feed freshness, UP/DOWN market prices, confirmed-market checkpoint counts, recent outcomes, BTC headlines, and the latest retrospectively linked evidence. The UTC clock, countdown, and evidence ages tick between two-second SQLite checks. A local server-sent event stream checks newly saved Coinbase ticks every 100 ms and updates the orange graph as they arrive; grouped history still refreshes every five seconds for recovery. A live local check delivered one new tick about 0.07 seconds after database receipt; this does not measure Coinbase source latency or BRTI alignment. The dashboard also opens its own authenticated read-only Polymarket US WebSocket on the backend and relays compact UP/DOWN last price samples and bid/ask updates directly to the local browser, without waiting for SQLite saves or exposing credentials. Saved quotes remain the fallback and evidence trail. The completed combined collector gathered Coinbase, REST, and Polymarket market books separately, limiting full-book storage to one per second. The displayed experimental baseline estimate recalculates from each fresh Coinbase tick and the latest saved volatility snapshot, using the same tick as the orange graph; it abstains when tick or volatility evidence is stale. It is not saved per tick. Separately saved forecasts updated about every 30 seconds during collection for evaluation. Neither estimate is a live Polymarket market price. The Polymarket BTC chart uses BRTI rather than Coinbase; the market WebSocket carries outcome prices, not a verified BRTI feed. Next: improve 15-minute data-quality display and assess BRTI licensing; do not start one-hour work yet.

- [x] **Collector operations and recovery milestone — October 2.** Per-database kernel locks and private local stop sockets support status/start/stop/restart; crashed owners release their locks and stale PIDs are never signaled. Fresh legacy REST heartbeats prevent accidental duplicate starts. SQLite online backup includes committed WAL data, validates integrity/foreign keys, and publishes only to a new destination. Recovery creates a separate database without overwriting the original. All 67 tests passed, including crash/restart, duplicate ownership, WAL snapshot consistency, corrupt-input cleanup and overwrite refusal. A live backup and recovered copy each contain 850 markets, 241,726 stream events, 1,587 snapshots, 1,580 predictions and 28 news events. Both passed integrity checks. The existing legacy collector was gracefully migrated, then the controlled stop/start restored Coinbase, Polymarket, REST and saved forecasts in 1.57 seconds. Collection remains local and open-ended with the 2 GiB stop-only ceiling; no boot service, backup schedule or retention was added.

## Ordered remaining roadmap

1. **Timely news (next):** characterize source delivery delays, add only justified sources, support controlled continuous polling, and preserve publication/first-seen provenance. Test coverage before treating news as a forecast input.
2. **Historical cases and baseline evaluation:** expand later distinct-market samples, characterize unavailable historical windows, compare timestamp-safe case signals and quote baselines on matched checkpoint sets, and discard signals that do not help. Reserve later holdout data.
3. **Additional numerical evidence:** verify a second exchange, then synchronized trades/books and optional derivatives where usable; evaluate incremental value independently. Preserve Coinbase/BRTI distinctions.
4. **OpenAI and memory:** configure API access plus a spending cap before any paid calls; persist independent analysis outputs and source links, cache/deduplicate requests, and fail gracefully at budget exhaustion. FTS5 and evidence links already exist.
5. **Models and ensemble:** train/calibrate only with sufficient independent labels; combine components only after chronological comparisons demonstrate value. No proven trading edge today.
6. **Dashboard and 1-hour expansion:** continue honest source/quality display; validate 1-hour sessions and evaluation separately after the 15-minute path is reliable. Hourly work remains deferred now.
7. **Deployment and storage:** plan capacity around the approximately 1 GiB database threshold; choose explicit retention, backup scheduling and persistent hosting only as authorized. The existing 2 GiB cap stops collection without deleting evidence.

**Parallel external dependency:** investigate licensed real-time BRTI access and parity if access becomes available. Official Polymarket confirmed outcomes remain usable for evaluation; Coinbase is a reference and does not reproduce the BRTI graph. No further eight-hour soak is planned; order execution remains deferred.

Each milestone is committed and pushed only after its relevant checks pass. Keep the code and this tracker synchronized.

## What the database contains today

The local `data/btc_intelligence.db` stores market records, Polymarket observations, one-minute Coinbase candles, streamed Coinbase ticker events, versioned feature snapshots and forecasts, retrospective market display-price history, feed health, confirmed results, and now sourced news headline references. The 30-day Coinbase backfill reports 43,200 complete minute candles. Live collection and news polling are local processes started by commands; neither is deployed to a separate server or installed as a background service.

## Active multi-market test

The bounded 15-minute collection window finished October 1, 2026 near 09:53 UTC (4:53 AM Chicago daylight time). It started near 01:53 UTC, stopped near 06:58 UTC during an app restart, and resumed near 07:00 UTC. The roughly two-minute interruption is accepted; the user does not want another eight-hour test. Logs are ignored local files `data/soak_20261001.log` and `data/soak_resume_20261001.log`. The read-only audit found 33 observed markets, 32 consecutive rollovers with no missing internal market starts, 32 outcomes confirmed by window end, 923 complete snapshots and 923 forecasts with no abstentions. One snapshot gap exceeded 90 seconds (150 seconds, at the restart). SQLite quick check passed with no foreign-key violations. Historical missing-window reports and 52 book-404 requests are listed separately from two live request errors. The same existing collector was restarted near 22:04 UTC in local open-ended mode (`--seconds 0`), with no eight-hour timer. Live checks showed current 15-minute discovery, subsecond-age Coinbase ticks, fresh snapshots, and live Polymarket books. This process is not a separate server or persistent service; stopping it stops those updates while the dashboard remains readable.

A separate resumable `history_batch.py --days 30 --end 2026-10-01T03:00:00Z` run scanned the 30 days before 03:00 UTC on October 1 and has finished. Its ignored log is `data/polymarket_30d_backfill.log`; chunk results are checkpointed in SQLite. The price-history retry completed and SQLite `quick_check` is `ok`. Local open-ended collection still needs the Mac awake.

A separate CoinDesk RSS poll finished near 09:31 UTC after the restart, using ignored logs `data/news_20261001.log` and `data/news_resume_20261001.log`. This was a bounded single-source feed, not continuous news coverage. At the three checkpoint sets, 25/25/24 saved forecasts had at least one previously seen BTC-tagged headline; news has not been used in or scored as a forecast input.

## Open verification

- One continuous run crossed a real 15-minute boundary: the expired market was reconciled after a brief discovery gap, and collection followed the next active contract. Repeated rollover and prolonged-outage recovery still need measurement.
- The Polymarket markets WebSocket authenticated successfully with the local developer API key; a 60-second read-only subscription saved live full-book updates for the active 15-minute market. The signed-key WebSocket is separate from the JWT-authenticated gRPC data-vendor route. Public REST access works without login. Sustained quote coverage and reconnects remain to be measured.
- Long-running storage retention and recovery after prolonged outages have not been measured. An open-ended collector now checks SQLite database plus WAL size every 30 seconds and stops at a configurable 2,048 MiB default ceiling without deleting saved evidence. The dashboard preserves and displays the `limit_reached` reason. A local restart confirmed the storage guard is watching while Coinbase and Polymarket feeds are live; hitting the ceiling was verified with a temporary database test, not by filling the real database. This cap does not implement raw-data retention.
- The post-run evaluation has 31/33/32 distinct confirmed markets at T-10m/T-5m/T-1m. Brier scores for the saved untrained price baseline are 0.208/0.131/0.003 versus 0.25 for 50/50. Chronological 60/20/20 score blocks are now available, but the latest blocks contain only seven markets each. T-1m directional accuracy is 32/32 in this small sample; this is preliminary, source-dependent, and not evidence of a trading edge. Coinbase is a reference, while BRTI determines settlement. No model tuning should use the latest block as both selection data and final holdout.
- Historical case matching has a preliminary paired retrospective report, but its sample is small. One CoinDesk RSS feed is polled every ten minutes during its bounded local run; it is neither all news nor a continuous stream. FTS5 search, eligible-context links and the local status dashboard exist, but the baseline does not use news or cases. OpenAI analysis has not run. Feature and forecast coverage depends on fresh public data; snapshots retain missing and lag flags when feeds fall behind. The baseline is untrained and uncalibrated.

## Next implementation: live validation and independent panels

Stay on 15-minute markets. The read-only `data_quality.py` report groups the 20 within-range historical gaps into four clusters (2, 8, 8, and 2 intervals). All 20 are absent from the saved normalized market table because the backfill saves only resolved markets with settlement prices; a separate API recheck found four listed as resolved without settlement prices and 16 absent from its returned market list. Investigate source availability before treating these as genuine missing contracts. The same report measures publication-to-first-seen delay for BTC headlines. A short October 1 feed check found the latest BTC item in Decrypt's RSS about five hours old and Cointelegraph's Bitcoin RSS newest item about six hours old; neither justified adding a source for 15-minute signals. Improve news timeliness before evaluating any news/context signal against the saved price baseline without future information. The local dashboard now labels the stopped collector prominently and loads correctly with no active saved market. BRTI access requires a separate licensing request. Do not schedule another eight-hour run or begin one-hour market work yet. Group related work into one milestone pull request rather than a PR for every commit.

## Decisions and evidence

- **Start with 15-minute markets.** The user chose this order; saved 1-hour data remains intact for later work.
- **Keep settlement separate from exchange prices.** Polymarket's BRTI result determines the label; Coinbase BTC/USD is a predictive reference feed.
- **Use one SQLite database initially.** It already stores the numerical evidence; relationship and FTS5 tables will join it when those layers are built.
- **Separate public and authenticated access.** Public Polymarket REST feeds the current collector. Its read-only markets WebSocket uses the developer Key ID and Secret Key, saved locally; it was live-tested without an order request. A separate JWT-authenticated gRPC route is documented but is not needed for this WebSocket.
- **Commit each milestone.** The user requested GitHub commits and pushes after tested milestones.

## Run and validate

From the project root, run `.venv/bin/python -m unittest discover -s backend/tests -v`, then `.venv/bin/python backend/app/streaming.py --seconds 60` for a bounded live check. See [README.md](../README.md) for setup. Inspect SQLite `feed_health`, `runs`, `feature_snapshots`, and `predictions` before declaring a live feed healthy.

## PP size-triggered rehearsal profile

- The generated PostgreSQL profile binds the initial A and byte threshold before the first write. The fixture measures actual partition allocation, verifies and removes both sealed predecessors through the existing generated archive transport, follows the bound profile after a repository restart, and stops rotating at fresh A.
- Run `python -m unittest discover -s backend/tests -p 'test_generated_size_cycle.py' -v`. The native cases launch a disposable socket-only PostgreSQL 17 cluster. The fixtures use small measured triggers. The 32 MiB generated-profile ceiling is a candidate test bound; neither that size nor a 72-hour production window has been qualified.
- The trial07 candidate binds the fresh origin and exact 32 MiB trigger to initial-A preparation, the one-use controller authorizations, the finite writer lease and its admission record, the active profile and the retirement permit. Existing origin policies remain independent. Terminal cleanup requires both verified physical removals and archives the final fresh A without deleting it.
- Before live qualification, require exact CI, reviewed trial07 cloud writer/reader and Storage policies, installed source/image/controller bindings, both privileged-change freeze windows, and retained trial05/trial06 fingerprints. No hosted role, VM deployment, collector activation, or retirement was performed by the offline work.

### Sustained 4 GB Benchmark admission

The Benchmark watch now has a stable origin, durable run intent, independently
supervised feeds and renewable PostgreSQL lease. Disposable PostgreSQL covered
expiry, ownership, explicit OFF and safe restart. A controller fixture covered
renewal and refusing to admit without the exact archive worker. The live
renewal, concurrent source controls and sustained archive rate require
Benchmark acceptance. [Operator procedure](../deploy/preprod/BENCHMARK_WATCH.md)
### Benchmark source and archive monitoring

The November 27 audit found that the original backlog alert was limited to
trial05/06. The saved Benchmark alert evaluates the active collector, three
source ages, Polymarket book receipts and archive lag. Its dedicated email
contact accepted one test notification. The source and archive sender now has
a host-local implementation for the continuous profile. Its loopback route
samples only that origin, reports A and B separately, and treats an unavailable
sample as unknown. Sustained sender operation and alert recovery require
the qualified continuous release. [Benchmark observability and installation](../deploy/preprod/BENCHMARK_MONITORING.md).

The actual PG17 application-role query took 1.015 ms execution and 3.125 ms
planning on a disposable table with 2,000,000 acknowledged rows and nine
pending rows. It visited nine outbox index entries and looked up one generation
ACK checkpoint and explicit operator intent by their primary keys. The missing historical counter returned
unknown. [Query plan](PLAN/evidence/pp-benchmark-telemetry-pending-index-2026-11-27.json).

## December 1 — Native ownership lock and loop-delay comparison

An offline PostgreSQL 17.2 fixture exercised the actual shared reader and
supervisor with the two-second deadline. A normal uncommitted writer UPDATE
allowed the ownership read. An exclusive relation lock produced the PostgreSQL
`Lock/relation` wait and SQLSTATE `55P03`. A separate test delayed the event
loop only after native ownership returned true. The supervisor rejected that
proof after the deadline. Both failed checks kept all feed callbacks closed,
and a subsequent borrow ended idle and read-only.

On the local arm64 macOS fixture, the diagnostic probe observed 253.224 ms
native time and 0.225 ms resume delay for the lock case. The loop-delay case
observed 0.344 ms native time and 2,103.414 ms resume delay. These controlled
cases distinguish two signatures and leave the historical cause open.

### Independent Benchmark feed controls

The continuous Benchmark profile has private per-source pause/resume commands.
Read-only viewers see durable preference and worker state. The operator's browser
holds a 30-minute source-only grant. Preferences survive session restart and
A/B changes. A paused model input suppresses the live estimate. Implementation
tests cover command scope, compare-and-set, and stale worker status. Integrated
live checks must show both other sources still advancing through PostgreSQL and
Supabase during each pause. [Private controls](../deploy/preprod/BENCHMARK_FEED_CONTROLS.md).


### Benchmark private collector status | December 1, 2026

The authenticated watch status request now reads the writer lease and the
operator’s explicit OFF marker in one PostgreSQL statement on the shared
read-only connection. The marker stays bound to the initial A generation as
the writer advances to B. A failed read returns HTTP 503 so the watch timer
can obtain a fresh status on its next tick. Native PostgreSQL tests cover
reader saturation and recovery, an unavailable lifecycle login, and an OFF
marker that persists when the writer is absent. Benchmark adoption is pending.
[Operator status tests](../backend/tests/test_postgres_shared_operator_runtime.py).


### Benchmark watch lifecycle controls | December 1, 2026

Benchmark watch mutations now share one native worker and one physical
lifecycle-role connection budget. An authenticated OFF request commits its marker and the writer fence together,
then reads both back. A slow source can still be stopping when the endpoint
reports durable OFF. The response reports its process state separately. Finalizers may release
only their original session UUID. A delayed enable rechecks the initial-A OFF
marker under the writer lock. If the caller abandons an enable during commit,
the native worker attempts to clear that UUID and reports an unconfirmed result
on failure. An authenticated retry can reconcile an interrupted OFF request.
The PostgreSQL regressions reproduce both earlier races and exercise cancelled
requests, a waiting old finalizer, physical close failure and actor transfer.
Benchmark adoption is pending. [Native watch control tests](../backend/tests/test_postgres_watch_control_lane.py).

### December 1 — Generated Compose qualification

Run 46815172901 timed out rendering a probe configuration on Ubuntu after 5.285s.
Allow each of the two test-only probe renderers 15s. Preserve process-group
cleanup, fail-on-error, the overall job timeout and all live controller budgets.
Apply the successful-push prerequisite to the preprod workflow copies as well.

### December 1 — Merge and qualification controls

Identical PR trees require the exact branch push to pass. Changed merge trees require successful integration. A superseded automatic environment report records both SHAs as SKIPPED. Manual qualification and deployment still require the current revision.


### December 2 — Disposable CPU burst qualification

- [x] Merge background dashboard stream release (#293, `6d06bf5`); exact
  source CI and verified merge candidate passed. Live API adoption is pending.
- [x] Prepare a separate GitHub-hosted Linux quota comparison using frozen .17
  source and generated PostgreSQL only; no credentials, live host access,
  vendor calls or changes to existing qualification/recovery deadlines.
- [x] Pass 10 local harness tests in 9.726s, including native three-source writes,
  exact source/content guards, local-only Docker context, actual profile
  validation and sanitized failure capture. Local native tests do not prove
  Docker CPU behavior. Review corrected the temporary-init TCP readiness race.
- [x] Linux run `46852459457` passed all four cases and owned cleanup with
  identical logical records and fresh ownership checks under 10 ms. Normalized
  persistence used only 0.056–0.058 cores, so it did not reproduce live pressure
  or justify a quota increase. Keep current quota; profile full-feed parser and
  concurrent work next. [Results](PLAN/evidence/benchmark-linux-cpu-comparison-2026-12-02.json).

[Experiment scope and limits](../deploy/preprod/cpu_burst/README.md).


### December 2 — Background dashboard update without collector restart

- [x] Publish API candidate .18 from `6d06bf5`: exact merged CI `46852098838`
  and publication `46853490867` passed. Verify manifest, tag, archive Git identity,
  checksums and requirements; install its reviewed API helper via the documented
  root-owned procedure. This is API .18 on collector .17, not a full release swap.
- [x] API-only update PASS at 09:43:22–44 UTC: same PostgreSQL, operator,
  calculation, lifecycle, writer session/epoch13/B and schema. ACKs advanced
  210424→210948; outbox advanced871793→872282. No collector OFF or restart.
- [x] Real Chrome dashboard at09:44:25 showed all3 BTC references, current
  WebSocket book, official target, live estimate and independent saved result.
- [x] Independent postflight09:46:32 matched the original archive-worker ID,
  image and zero restarts plus all protected process identities. Same B remained
  ON,214150verifiedACKs/26pending/1.700s oldest; all3 feed ages under2s.
- [ ] Measure live CPU savings after background tabs have loaded the new page;
  do not infer savings from deployed code alone. Keep old A/B and raw retirement
  settings unchanged. Current 100-row option remains inactive.

[API-only evidence](PLAN/evidence/benchmark-api18-background-stream-adoption-2026-12-02.json).


### December 2 — Avoid duplicate WebSocket book hashing

- [x] Profile 150 recorded Coinbase and 150 full Polymarket books on exact .17
  with private PG17. Full-book canonicalization was a measured parser cost.
- [x] Construct the final timestamped WS identity once, preserving existing
  REST and missing-time fallback identities and raw-payload serialization.
- [x] ABBA replay: 1.1975→0.8936 ms parse/pre-display thread CPU per PM book,
  25.37% lower in this stage only. All 4 databases had identical raw/outbox rows
  (301 including metadata). Root 28 focused/native continuity tests passed 2.708 s.
- [ ] Pass exact source CI and verified integration; qualify a preserving live
  collector adoption separately. The running collector remains .17; API-only .18
  is already live. No whole-VM or CPU-credit improvement claimed from this replay.

[AWS follow-up](PLAN/evidence/benchmark-aws-cpu-followup-2026-12-02.json) shows
credits 91.034→86.226% 08:45–09:45UTC, not exhaustion. Continue measuring sustained
CPU demand. [Candidate evidence](PLAN/evidence/benchmark-websocket-final-id-cpu-2026-12-02.json).


### December 2 — Preserve Market layout and research readouts

- [x] Inspect legacy source and real deployed .18 dashboard. Confirm research
  decisions currently appear under Models; preserve the existing Benchmark
  layout while moving that exact block back into Market's forecast card.
- [x] Preserve unsupported ensemble / disabled paid AI, saved-vs-live separation,
  feed controls, hidden-tab scheduling and all other cards/styles.
- [x] Reject stale/missing/future/wrong-market model evidence; missing ensemble
  probability no longer implies HOLD_DOWN. Three Node contract tests pass.
- [x] Required Chromium tests 3/3, zero skips, 12.625 s: placement, mobile 390 px,
  paired live50/50 update within 5 s without replacing saved abstention, rollover,
  stale inputs, hidden subscription release and independent feed controls.
- [ ] Exact CI/integration and qualified API-only deployment; prove upstream
  collection and archive continuity. Full backend/collector replacement still
  follows its separately qualified route.
- [ ] Measure delayed baseline input phases. Current baseline uses DB-hydrated
  Coinbase reference plus target/volatility/time; venue book prices and model
  probabilities are distinct. Do not manufacture values to mimic the venue.

[Current plan](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--market-layout-and-collection-preserving-updates).


### December 2 — Unexpected renewable-watch stop during UI review

- [x] Confirm unexpected OFF at 14:29:29 UTC: failure ownership.lease_lost,
  same B/epoch 14, no explicit OFF; operator/PG containers unchanged with
  no restarts/OOM. No new dashboard deployment or collector command had run.
- [x] Trace host renewal HTTP 409 → intent held/HTTPError → old lease expiry
  14:27:01.074734UTC → fast false_owner 2.314 ms → session stop 14:27:02.348720.
  This is not an observed 2 s ownership timeout. Internal 409 cause remains open.
- [x] API still responds (58 SSE snapshots, median 252 ms); baseline correctly
  unavailable while off. After-stop pending 0 / free 70.4 GB are current observations,
  not proof that capacity was safe at the earlier failed renewal.
- [ ] Identify exact Grafana notification; candidate is configured
  collector_stopped_while_requested. No billing/plan change to dismiss modal.
- [ ] Qualify a bounded fresh-proof renewal recovery fix, then safely restore
  collection through the existing control path. No cached ownership or new
  deletion authority; old A/B stay intact. UI work remains separate.

[Evidence](PLAN/evidence/benchmark-renewal-stop-2026-12-02.json).


### December2 — Restore existing watch while fixes stay separate

- [x] Preserve stop evidence and acknowledge the recorded failure via the
  established private OFF control. Refresh production OFF independently.
- [x] Resume original.17 on the same B/epoch15 at14:44:11UTC; no deployment,
  migration, collector container restart or retained deletion. Roughly17minutes
  were not collected; do not claim the gap was backfilled.
- [x] At14:47:10UTC verify process ON, lease renewed through14:48:59,
  fresh saved WS quote,1646session quotes saved/1296archived (cached count),
  same B. Coinbase provider freshness still requires investigation.
- [ ] Qualify narrow renewal409 retry, automatic recovery policy and live
  adoption separately; never turn intentional OFF or source pause back ON.

[Recovery evidence](PLAN/evidence/benchmark-existing-watch-recovery-2026-12-02.json).


### December 2 — Repeated renewal409 and fresh retry repair

- [x] Preserve second-stop evidence: same B, epoch16, renewed through15:09:47.838,
  then false_owner in4.737ms and session stop15:09:57.982UTC. No deployment caused
  either stop. Internal409 cause remains unknown.
- [x] Implement fresh next-tick retry for renewal HTTP409 only. Retain exact
  UUID, expiry, explicit OFF, capacity and authenticated-status checks; never
  treat an opaque response as confirmed renewal.
- [x] Pass21 focused watch/native PostgreSQL tests, zero skips,1.846s, including
  expiry, ownership transfer, OFF, capacity and server-committed opaque response.
- [ ] Exact source CI, integration and qualified release adoption before another
  live restart. Automatic recovery and no-stop component adoption remain separate.
- [ ] Fix missing CI environment evidence in a parallel lane without concealing
  the original qualification failure or manufacturing a passing report.

[Current evidence](PLAN/evidence/benchmark-second-renewal-stop-2026-12-02.json).


### December 2 — Preserve CI evidence when checkout fails

- [x] Trace CI Preprod46910261254: checkout used179s and hit the3min job
  timeout; Python/report producer never ran. The later punycode warning did not
  cause the missing environment.json.
- [x] Prepare honest BLOCKED/not_started report before checkout in RUNNER_TEMP,
  preserve authoritative producer results, reject missing/malformed/exit-mismatched
  reports and retain uploader missing-file errors. Explicit4/1/2min setup/check
  bounds fit a9min CI-only job; runtime limits and release gates are unchanged.
- [x] Pass31 environment qualification tests and7 actual workflow-shell cases.
- [ ] Exact source CI/integration and targeted trusted-main workflow adoption;
  preprod-only merge cannot change workflow_run controls. Observe real artifact.

[Failure and repair evidence](PLAN/evidence/preprod-ci-missing-report-2026-12-02.json).


### December2 — Observe renewal refusals without exposing secrets

- [x] Add fixed allowlisted phase/reason and bounded elapsed-time logging to
  the operator renewal path. Keep genericHTTP409 response, SQL predicates,
  ownership deadlines, ControlBusy arguments and retry semantics unchanged.
  Logs never include exception payload, arbitrary class/SQL text, credentials
  or writer UUIDs. No new SQL or admission authority.
- [x] Pass66 focused nativePG/control tests, zero skips,10.885s, including
  real writer-lock timeout, occupied control lane, pending cap, disk, explicit
  OFF, expired/transferred ownership and a caller timeout before later commit.
- [x] Merge trusted-main CI report fix#299 normally atf38745bd after exact
  source46914815324 and integration46914832403 passed.
- [ ] Final combined sourceCI, real CI report artifact and qualified adoption.
  Controller-only replacement cannot install operator-side diagnostics.


### December 2 — Fix growth-sensitive raw inventory sorting

- [x] Separate the lease-renewal live stop from deployment preflight failure.
  #298 passed exactCI and published.19, which remains undeployed.
- [x] Actual read-only trace: raw.events first metadataFETCH returned53400,
  13.601s; earlier7 core-table checks passed. PostgreSQL logs independently
  confirm temporary-file limit. No data, role or resource limit changed.
- [x] NativePG17 reproduction1,050,000rows: old sort53400; bounded native
  ranges10.395s, exact oracle digest/allrows.7 native+12 resource tests passed;
  ICU numeric, duplicates, snapshot and page carry covered.
- [ ] Exact repair CI, complete actual Benchmark inventory/recovery/restore,
  qualified successor adoption, fresh3-feed local/hosted readback and live UI.
- [ ] Fresh lease-headroom warnings and inventory last-success/growth preflight
  signals; sustained failure-injection/growth acceptance before72-hour rollout.
- [x] CI report repair#299 verified on real46915410079 artifact; server address
  documentation redactions#300/#301 merged. Historical/operational bindings remain.

[Current checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth)
· [Evidence](PLAN/evidence/benchmark-raw-inventory-sort-2026-12-02.json).

### December 2 — Measure recovery before another cutover

- [x] Complete one real read-only eleven-table inventory and all22 generation
  catalog entries:237.260s, raw54.696s and full outbox140.163s. Exact raw and
  outbox digests retained in the checkpoint evidence. No installed code changed.
- [x] Identify that two scans at this rate exceed the300s recovery gate; hold
  cutover rather than extending limits or treating one scan as recovery proof.
- [x] Test local byte-equivalent full outbox hashing and compact raw sorting
  with native-order witnesses and same-snapshot fallback. Combined VM timing
  remains unmeasured; local speed gains are not live acceptance. Corrected
  candidate passed11 mandatory native tests, zero skips,14.176s; explicit output
  order, whole-batch refusal, both million-row algorithms and ICU fallback pass.
- [ ] Combined exact CI, actual two scans plus restoration/reserve, qualified
  adoption, then fresh collection/three-feed/archive/dashboard acceptance.

[Master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth).

### December2 — Combined recovery measurement remains held

- [x] Exact sourceCI46933213944 passed all7 jobs for0bf543a1.
- [x] Actual combined read-only first pass166.452s matched every prior full
  inventory record; raw25.994s/full outbox136.225s. Second pass reached the
  unchanged deadline in outbox after raw26.692s; no SQLSTATE reported.
- [ ] Two complete passes, post-catalog, restoration and adoption: NOT PASSED.
  No deployment, restart, data mutation or retained-generation deletion.
- [ ] Finish bounded outbox profiling and review coherent recovery budget
  across controller, transport, job and rollback. Keep existing limits until
  separately qualified. Required GitHub integration status is also missing;
  one normal close/reopen recorded, no repeated trigger or status bypass.

[Measured checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth).

### December2 — Coordinate the measured deployment and recovery budgets

- [x] Review normal CD's three full inventories plus ACK scan:635.581s
  projected from measured phases before other work; current600s is insufficient.
- [x] Build offline Benchmark-only1200s work/480s recovery/1710s transport
  candidate. Entry uses its advertised clock; one fresh recovery is bounded.
  Core66 focused tests passed; root independently passed36 core tests and31
  environment-pipeline tests. Stale policies are refused, oldPP unchanged.
- [ ] New exactCI, complete actual path timings with20% reserve, reviewed
  publication/adoption. This policy is not installed. Post-migration stop/preserve
  and pre-DDL restoration are separate paths; each needs its own complete proof.

[Parallel recovery plan](PLAN/BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md).

### December2 — Reject the unproven outbox serializer on real page evidence

- [x] Three fixed1023-row Benchmark buckets passed read-only profiling and
  ABBA exact-hash comparison. The candidate was selected but slower on all
  three pages. Keep native complete-row serialization in the release.
- [x] Preserve the failed fullscan and positive raw-sort results separately.
  Empty-channel roundtrips about1ms; independent warm plans had no PostgreSQL
  shared reads. No cold-I/O or one-way network claim is supported.
- [x] Resource/protocol regressions17/17 pass after retaining native serializer.
- [ ] New final candidate CI and measured480s two-scan qualification; no host
  policy, data or collector state has changed.

[Actual page profile](PLAN/evidence/benchmark-outbox-page-profile-2026-12-02.json).

### December2 — Final native-outbox read-only two-pass measurement

- [x] Both actual full11-table inventories and22 catalog records match the
  prior snapshot.171.877s and180.180s passes;383.989s complete diagnostic
  under480s. Old300s acceptance remains false. No fencing/restoration occurred.
- [x] Report narrow384s target margin honestly:0.011456s; hard-limit margin
 96.011456s. This single run does not establish repeatability or growth.
- [x] Final92f6f45 sourceCI46934751657 all7 PASS; actual Linux metadata11/11
  passed with zero skips. Preserve experimental0216 provenance and separate
  exact tree/19-member equivalence; do not relabel it as a release receipt.
- [ ] Required integration, exact release, fresh operational preservation,
  real recovery/restoration and live3-feed acceptance remain before ON.

[Recovery plan](PLAN/BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md).

### December2 — Merge accepted source; hold publication on CI-index evidence

- [x] Merge#302 at0d22323f normally after source and full merge-tree suites
  passed. Exact merged push46936413149 all7 PASS; metadata11/11, zero skips.
  Native generated qualification476.263s under600s; late native75.719s under90s.
- [x] Stage controller20760890 locally; all19 members equal merged source,
 291522 expanded bytes within294912. Private v5 packet26/26 tests and
 independent review pass. No executing/installing authority from these tests.
- [x] Preserve publication46938929656 failure: prepare hold, all external
  package/tag/release steps skipped. Log reports a generic required-check hold;
  canonical CI listing still omits the passing run. No blind retry.
- [ ] Main controls#303, canonical CI evidence recovery, exact publication,
 fresh operational preservation and real recovery/restoration before deployment.
- [ ] Resume Benchmark collection only after accepted CD/readiness and fresh
 production OFF; verify3 feeds, saved/hosted records and dashboard while live.

Collector remains OFF at the last verified observation; all22 generations are
retained. No database, source-role, production or live-policy changes occurred.

### December2 — Exact successor publication recovered

- [x] Canonical source-run listing recovered; main controls#303 merged.
- [x] Fresh create-only.20 publication46955449059 passed with source0d22323f,
 sourceCI46936413149 and controls92f27718. Downloaded checksums and all19
 controller members independently verified; no runtime deployment implied.
- [ ] Fresh publication-bound preservation capture (running), actual recovery
 and restoration, controller adoption, accepted CD, then live3-feed acceptance.

Collection remains OFF; retained A/B and all20 older generations remain intact.

- [x] Publication-bound preservation passed19:50UTC: complete11 inventories
 and22 catalog entries equal prior evidence,978936 outbox/0 pending, original
 physical identities retained.208.081s transport /206.705s native. This is a
 single read-only observation; actual recovery/restoration remain unproved.

### December2 — Maintenance preflight catches kernel swap-policy drift

- [x] Preserve refused OFF attempt: failure occurred in read-only guard before
 sending OFF. Actual kernel swap.max=`max` despite Docker no-swap configuration.
- [x] Verify same PG identity,1GiB RAM/1CPU, swap.current0 and host SwapTotal0.
 This is effective-policy drift; no evidence ties it to prior renewal failure.
- [ ] Qualify exact current1GiB/B16 same-value Docker reconciliation and literal
 kernel0 readback, then fresh custody/maintenance proofs. Never weaken guard.

No OFF/leave, restart, controller installation or data mutation has occurred.

- [x] Actual same-value quota reconciliation20:07:43UTC passed in3.510s with
 exactly one Docker update. Stock kernel swap.max/current0, same original PG
 identity/1GiB/1CPU and all other bindings unchanged; no container restart.
- [ ] Post-fix full preservation capture (running), separate successor attempt
 chain, actual recovery/restoration, controller adoption/CD and live acceptance.

- [x] Actual old-controller OFF/worker drain/leave passed. Generated.17
 application services restored, collector disabled, no PostgreSQL recreation,
 cloud or retirement enabled. Dashboard is temporarily generated test mode.
- [ ] Fresh generated custody capture (running), real recovery/restoration,
 candidate controller install/CD and live acceptance remain before ON.

- [x] Generated custody capture completed197.093s; cross-phase comparison
 correctly HELD on two generated entries. All22 catalog and retained origins match.
 Generated45 pending rows became acknowledged and45 archive rows appeared.
- [ ] Prove exact IDs/payload/ACK-only and append-only changes by reconstructing
 both historical digests in one read-only snapshot before any rehearsal staging.

- [x] Actual read-only exact45 drain proof passed20.216s: all canonical bytes,
 historical reconstructed digests and current digests match exactly.
 Stock kernel0/physical identities preserved; no mutation or deletion authority.
- [ ] Fresh full current generated PRE (running), actual timed recovery and
 restoration, then controller install/CD/live acceptance remain pending.

- [x] Fresh current generated captureacd91afb matched all11/22 and original
 generated services; exact bridge is bound in remote PRE.
- [x] Stage/launch actual cd60bab9 rehearsal once. At20:40UTC snapshot/fence
 markers exist and unit is active; no final/restoration receipt yet.
- [ ] Require both timed cases≤384s and full durable success, then fresh POST
 and exact controller installation/CD before collection ON. No concurrent probes.

- [x] Actual cd60 rehearsal PASSED: prep137.787s, complete fenced core317.771s
 and independent stock restore143.192s. Both cases below384s target/480s hard.
 Two whole inventory maps match current PRE and each other;22 generations,15
 origins and original PostgreSQL/four app IDs preserved. No OOM/swap observed.
- [ ] Fresh POST (running) must prove full11/22 and restarted original app
 processes; then exact install/identity/CD and live acceptance before ON.

[Actual recovery evidence](PLAN/evidence/benchmark-real-recovery-rehearsal-2026-12-02.json).

- [x] Actual second POST41c8e7f7 passed full11/22, original PG and same four
 CIDs with restarted processes. First refused capture/error-response loss is
 preserved separately; its cause remains unknown.
- [x] Install20760890, verify restricted identityfe809afa and read back
 Benchmark environment pin. Normal.20 CD46970126418 preflight PASS.
- [ ] Supply one reviewed ephemeral private runner to queued deploy, verify
 exact CD/current data/readiness, then admit collector with fresh production OFF.


### December 2 — Benchmark .20 initial sustained acceptance completed

- [x] Normal CD46970126418, source0d22323f/controller20760890, native admission
 and structured archive resumed on the same retained B/epoch17. A and20 older
 generations preserved; production and raw retirement unchanged.
- [x] Same-session baseline22:02:54→23:21:01UTC:78m6.962s,72 sampled lease
 advances, five boundary observations (two browser/three API), all desired feeds ON.
 The73 periodic samples span71m18.68s; initial408.28s gap has independent spot checks.
- [x] B gained109,353 verified ACKs,23.27 records/s average. Peak sampled pending868
 /oldest27.74s; final169/4.02s. Later23:37UTC spot783,156 ACKs/12 pending.
- [x] Exact23:16API records for all three sources matched canonical bytes and
 hosted revisions at23:29UTC. A separate newest512-ID probe is unverified;
 no corruption claim or reassignment of its failed receipt.
- [x] Typed logs captured three writer-lock renewal refusals and21 unavailable
 episodes followed by running.20 unavailable observations were TimeoutError,
 two watch_renewal_unavailable. No individual HTTP409→success pairing established.
- [x] Two5s resource intervals and paired49.98min sizes recorded. Final host
 available2.64GiB, no observed swap/OOM; operator hit0.25CPU allowance,98% periods
 throttled. Database growth0.394GiB/hour, filesystem available64.80GiB.
- [x] Native successor-ownership renewal regression passed exact source CI;
 documentation/evidence integration remains in PR304, with no deployment needed.
- [ ] Continue beyond prior~7h26 failure horizon and qualify72-hour growth/recovery
 separately. Keep current quota/session unchanged; offline profile qualification
 is required before any CPU adoption. Sampled resource pressure is not causation.

[Full acceptance, input hashes and limitations](PLAN/evidence/benchmark-20-sustained-acceptance-2026-12-02.json).
[Current master checkpoint](PLAN/INTELLIGENCE_REBUILD_PLAN.md#december-2-2026--collection-recovery-and-inventory-growth).


### December2 — Safe72-hour archive/retirement preparation (additive, offline)

User authorized agents to implement fixes while collection stays ON and oldA/B
remain intact. [Connected workstream and exact live gates](PLAN/BENCHMARK_72H_ARCHIVE_QUALIFICATION_2026_12_02.md).

- [x] PR304 merged normally; same installed.20 B/epoch17 remained ON at10:02p.m.
 Central,1,150,862 structuredACK/42 pending, all three feeds fresh.
- [x] Actual cloud inventory: Pro/Micro,12GB disk provisioned,8GB included,
 spend cap ON/quota warning. Database read/write;0.342GiB/hour over65min.
- [x] Native qualification tools implemented: bounded260-object metadata paging,
 129-object/64,500-row raw-v1 interrupted/resumed proof,22 protected-ID planning
 scope and exact byte-domain/two-slot capacity arithmetic. No deletion authority.
- [ ] Complete exact CI and independent review; generated success is not live adoption.
- [ ] Cost decision and cooldown before64GB proposal; no billing/cap changes yet.
- [ ] Genuine hosted revision/permissions proof, scalable bounded source/index
 custody and fresh full raw+structured readback through exact retirement.
- [ ] Shared outbox/core retention/replay, scalable controller inventory and
 collection-preserving new-series adoption. No raw-only cleanup capacity claim.
- [ ] Representative volume and real A→B→fresh A test, then timed72h legs.

Existing watch rawStorage/retirement is disabled, retirement SQL enumerates
only legacy/trial scopes, and old A still occupies its unique slot. Existing
24-request20s cycles and final192-request128MiB240s proof limits are unchanged.
The64,000-row catalog figure describes500-row raw chunks×128 objects; the
older diagnostic probe uses25-row chunks. Neither describes a Supabase row cap.

- [x] Confirm actual provider versioning docs and project schema. Existing private
 market-raw bucket isDISABLED/unchanged. Added a default-off version-pinned REST
 reader candidate with fixed new bucket/origin, scoped credential sanity checks,
 exact bytes/SHA and absolute async request/operation deadlines. No live calls.
- [ ] Actual hosted private access, object-version retention/deletion denial,
 policy/caching semantics and replay remain unqualified; alpha versioning is
 not Object Lock or independent local-deletion authority.


### December2 — Approved capacity and isolated archive setup

- [x] PR305 passed exact source CI47034970636 and required merge checks; merged
 normally at28bef3b7. Qualification tools remain disconnected from live collection.
- [x] User approved64GB Supabase disk and usage overages. Spend cap disabled
 and confirmed in UI at approximately05:04UTC December3.
- [x] Resize applied at approximately 06:33 UTC on December 3; see the current checkpoint above.
- [x] New empty private market-raw-benchmark-cycle-01 bucket created with versioning,
 no automatic expiration and exact2MiB limit; SQL confirms settings. No bucket-specific policies provisioned.
 Existing market-raw remains private/versioning disabled.
- [x] At05:10:36UTC, same B/epoch17 and actor remained ON with valid lease;
 three feeds fresh;1,253,296 verified structuredACK/609 pending, oldest20.845s.
 Sealed A remains334,704ACK/0pending. No live retirement or raw archive enabled.
- [ ] Hosted permission/version-loss qualification, bounded shared retention,
 exact reviewed runtime finalizer and representative72h proof remain required.

### December2 — Canonical integrity and generated retirement follow-up

- [x] Reproduce old verifier accepting JSON1→true; canonical-byte comparisons
 reject it in local verification and authenticated upload readback.
- [x] Native generated A→B→fresh A exercises two actual partition DROPs after
 stock full raw/structured verification, successor commits and raw replay parity.
 Lost versions, altered structured data, reader lease and manualOFF retain data.
- [x] Offline HTTP/version bridge plus existing native paging/resume suites pass
 16/16 on a restricted shared foundation; roles, grants, schemas and rows restored.
- [x] Root lifecycle/version/retirement focused run48/48, zero skips,21.627s.
 Final shared-retention fixture4/4 external, zero skips,0.363s;17 combined
 standalone retention/CI-control tests passed, zero skips,1.570s.
 Existing lifecycle/scoped archive/history suites passed37/37 on the correctly
 ledger-migrated generated foundation with its actual three-connection lifecycle cap.
- [ ] Complete peer review, restricted-CI registration and exact source CI for
 this follow-up. These results do not authorize hosted or72h retirement.
