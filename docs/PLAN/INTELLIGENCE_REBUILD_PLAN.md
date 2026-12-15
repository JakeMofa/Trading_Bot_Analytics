# BTC Intelligence master plan

Use this page as the entry point for a new chat or worktree. Start with the
latest checkpoint below, then open the linked plan for the workstream.
The newest dated checkpoint sets the current order of work. Earlier notes
preserve their original scope, results, and decisions. Check the release and
environment named in each note before applying its operational steps.

- [Current PP checkpoint](#december-15-2026--finish-lock-fix-and-benchmark-adoption)
- [Supabase and PP performance baseline](#supabase-and-pp-performance-baseline)
- [Plan map by workstream](#plan-map-by-workstream)
- [Session handoff](SESSION_HANDOFF.md) · [Milestone checklist](../MILESTONES.md)
- [Long-term product phases](#master-roadmap)

## December 15, 2026 — Finish lock fix and Benchmark adoption

The earlier merged fixes were not deployed. The installed Benchmark remains
`.20`; fresh read-only inspection found global collection OFF at epoch 18,
A sealed and B retained, with no pending structured records. Empty backlog
while OFF is not evidence that archiving can keep up with three live feeds.
The last recorded renewal failure does not identify the historical lock holder.

- [x] Reproduce an admission-lock convoy with actual PostgreSQL: producers took
  writer SHARE before waiting for admission, unnecessarily blocking renewal.
- [x] Fix lock ordering without weakening writer fencing. Native regression
  proves renewal succeeds while producers wait and explicit OFF rejects queued
  producers before any write. Independent review and existing ownership tests pass.
- [x] Add optional numeric-only archive phase timings, including failed readback;
  integrity failure still prevents ACK. This adds evidence, not throughput.
- [x] PR #310 passed all seven exact source checks (run49606975247,
  attempt2), required merge verification, and merged at `ffbf98863f2b`.
- [ ] Complete preservation baseline before deployment. The installed stock
  fingerprint scan failed at FETCH over1,968,158 raw records after68.717s,
  under the unchanged19s statement/480s total bounds. Optional per-generation
  counts are excluded; the complete stock inventory remains mandatory.
- [ ] Qualify the smallest identical-digest scan improvement at actual volume.
  Then publish/deploy the normal successor and restore three feeds. A changed
  controller requires its normal separate qualification; offline success alone
  is insufficient. The four-binary-range candidate passed one real raw scan in
  96.426s but failed both full-inventory and repeat resource runs. Do not mark it
  qualified. The PG cgroup was near1GiB while the host had2.6GiB available;
  the repeat read9.38GB, hit35,930 memory-max events, and had noOOM/swap.
  AWS burst capacity remained99.5%. Qualify a reversible OFF-only memory/cache
  experiment before adopting a new profile; this is a hypothesis, not proof that
  memory caused the earlier collector stop.
- [x] Qualify and run the reversible OFF-only memory comparison. At2.5GiB,
  the same1,968,158-row raw digest completed in81.910s with no new memory-max
  event orOOM. PostgreSQL kept its PID and safely returned to1GiB. This is
  raw-scan evidence only; the slowest first FETCH was18.044s against19s.
  A complete inventory, recovery and supported profile adoption remain pending.
  The scope's manager/kernel no-swap policy was also repaired and verified;
  no swapping was observed and its historical reset cause is unproven.
- [ ] Fix the next measured blocker: the complete2.5GiB diagnostic passed
  all nine ordinary metadata tables (raw78.481s, identical digest) but failed
  the outbox's first manifest FETCH after19.584s. The original1GiB quota was
  restored with noOOM. Qualify bounded manifest construction before another
  full run; do not attribute this failure to payload hashing or raise SQL limits.
- [x] Implement and independently test bounded two-pass outbox manifests with
  unchanged native payload/ACK digests and shared snapshot. No global descriptor
  list or SQL-limit increase. Native parity and concurrent/unknown-origin cases
  pass; next run the exact candidate against retained volume before adoption.
- [x] Combined retained-volume inventory passed: all11 tables/15 allowed
  outbox origins in312.973s, exact raw digest, watch1,840,513rows/zero pending.
  New manifest headers max0.460s; full payload hashing max1.361s per request.
  PostgreSQL returned safely to1GiB with noOOM. Old207 completed its normal
  480s-profile LEAVE, restoring generated OFF without recreating PostgreSQL.
- [ ] Qualify the measured Benchmark900s recovery profile at a720s target.
  Two equivalent inventories alone project625.945s, beyond the old480s cap.
  Work1800/transport2730/job48min leave150s outside SSH. Legacy600/180,
 19s SQL and collector lease guards stay unchanged. Actual paired recovery,
  resource/controller installation and successor deployment remain pending.
- [x] Prepare the named100-row Benchmark watch archive ceiling, with default50
  and256KiB/readback guards unchanged. Profile and native integrity tests pass.
  Select the canary before collector ON; measure actual rows/bytes and ACK/backlog
  under three feeds. Prior50-row throughput is historical context, not a causal
  live comparison. No100-row activation or live throughput is yet proved.
- [ ] Authenticate scoped hosted readback and compare preserved A/B fingerprints.
- [ ] Measure arrival and verified ACK rates, pending count/oldest age and source
  freshness together across rollovers. Prove backlog catches up while collecting.
- [ ] Only afterward qualify representative 72-hour archive/retirement capacity;
  keep automatic 72-hour swaps and deletion disabled in this recovery.

[Connected recovery workstream](BENCHMARK_LOCK_RECOVERY_2026_12_15.md) · [Sanitized evidence](evidence/benchmark-lock-recovery-2026-12-15.json).

## December 2, 2026 — Archive backlog and source recovery

**The installed `.20` collector failed three-feed continuity.** At 06:38:09 UTC on
December 3, the same B writer at epoch 17 held a valid lease. The latest
Polymarket and Coinbase reference receipts were 241s and 243s old. Robinhood’s
was 0.59s old. The last Polymarket quote commit was at 06:34:07 UTC. B’s cached
archive sample showed 1,405,563 verified ACKs and 2,546 pending. The earlier
manual recoveries were temporary. Keep old A/B intact and hold the 72-hour
rotation. [Incident and recovery evidence](evidence/benchmark-archive-pressure-recovery-2026-12-02.json).

Operators recovered the two held readers at 06:39 UTC. At 06:41:50 UTC all
three had recent PP receipts (Polymarket 0.75s, Coinbase 2.69s, Robinhood
0.82s). Coinbase’s provider timestamp was 15.29s old. B had 1,412,510 ACKs
and 1,105 pending in the latest archive sample. This point-in-time recovery
leaves the failed continuity result in place.

- [x] PR306 passed exact source CI47042095571 and all required merge checks;
  merged at`61c079bc`. Its canonical archive integrity and generated retirement
  work is not installed on the running collector.
- [x] Observe the actual live limitation:400 successful worker pages,29.78
  verified ACK/s over the captured interval, no retry/hold in that log tail.
  Highest exact backlog sample9,743; no observed worker exit or count>10,000.
- [x] Detect false reassurance from overall ON: Polymarket/reference and
  Coinbase stream held while Robinhood remained fresh. Old generic log codes
  do not establish the underlying error; admission pressure is consistent with
  the timing, not proven retrospectively.
- [x] After draining to one pending row, recover held readers with existing
  revision-checked per-feed controls. No global ON/OFF, deployment, source-image
  change or collector-process restart. Missing ticks remain missing; Polymarket
  display-session counters reset separately from durable generation ACK totals.
- [x] Implement and independently test exact pre-write capacity retry under the
  same valid owner; OFF, expiry, owner change and ambiguous/fatal write errors
  still refuse. Separately prevent an over-cap backlog from blocking bounded
  verified archive drainage. Store/admission/renewal10,000 bound stays unchanged.
- [x] Exact source `8bf7233` passed all seven CI jobs, and required PR checks
  passed. PR #307 merged into preprod at `ffba9aee` at 06:38:26 UTC.
  [Source CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/47049765832) · [PR #307](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/307).
- [ ] Deploy the merged fix under the reviewed Benchmark procedure, then repeat
  live source continuity and backlog measurements.
- [x] Supabase applied the 12→64 GB database disk resize at approximately
  06:33 UTC. Micro compute, 3,000 IOPS and 125 MiB/s remained the same.
  Post-resize SQL showed `default_transaction_read_only=off` and 8,677,250,739
  database bytes. The disk increment costs about $6.50/month over 12 GB, or
  $7/month above the 8 GB included allowance. The organization spend cap is disabled.
- [x] The authorized hosted Storage test passed all six phases. Its scoped
  reader recovered the same 98-byte V1 after replacement and after a delete
  marker became current. The catalog confirmed two archived data versions
  and one current marker. Both test accounts were subsequently signed out and
  banned, and both access permits were removed. [Hosted version and access evidence](evidence/hosted-storage-cycle01-2026-12-02.json).
- [ ] Qualify ongoing provider retention and production-scoped replay, bounded shared
  retention, actual retirement and representative72-hour capacity before new cycles.

The old image held readers again around06:10UTC December3. A second supported
per-feed recovery at06:16UTC preserved the same global epoch/session. Manual
recovery is temporary. PR307's first CI attempt passed318 of319 native cases;
the selector test required one literal index name. The test now qualifies real
index properties and bounded scans, adds buffer/temp-I/O checks and emits plan
diagnostics before assertions. The corrected source passed CI and merged. At this checkpoint
the Benchmark still runs the prior image.

A later CI run caught a selector-plan edge case. Independently, 50,000 foreign
NULL-generation records made the earlier NULL probe visit 150,001 filtered rows
and 4,996 buffer pages. A reverse seek on the existing pending index reduced
that fixture to 15 buffer pages; seven restricted native tests passed, including
invalid-generation refusals and exact cleanup. The work bound counts returned,
filtered and rechecked rows, with the same eight-row and 64-buffer limits.
The CI failure’s original plan was not retained; it is not established as the
cause of any live incident. No runtime change was deployed.
[Bounded seek evidence](evidence/benchmark-null-group-seek-2026-12-02.json).

- [x] The bounded NULL-probe correction passed all seven source CI jobs at
  `ae7dbea75297adf70e093edc7a0fcb22c4435eb0` and the required Verified merge
  candidate check. PR #308 merged at 07:12:23 UTC on December 3 as
  `ff4569e6badfa9b2adb8481c5522eee60e2d05d5`. Benchmark still runs `.20`.
  [CI run 47054801025](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/47054801025) · [PR #308](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/308).

Hosted aggregate statistics also recorded 7,364 writer statements and 3.782s
server execution during 111.679s. This excludes network, client/pooler waits and
service pacing, and does not identify which excluded phase dominates.
[SQL timing sample](evidence/benchmark-hosted-writer-sql-delta-2026-12-02.json).
A separate read-only worker-container probe at 07:15 UTC observed a 54.09ms
median and 108.68ms maximum over ten tiny SQL requests. Fresh scoped connection
checkout took 581ms; the existing worker reuses its own connection, so this is
not a per-page connection cost. These measurements do not decompose a full
archive page or qualify RPC or the 100-row flag. [Client round-trip sample](evidence/benchmark-cloud-roundtrip-2026-12-02.json).

[Connected archive workstream](BENCHMARK_72H_ARCHIVE_QUALIFICATION_2026_12_02.md).
No CPU quota,100-row option, raw retirement or new live origin was enabled.

## December 2, 2026 — Safe 72-hour archive and retirement preparation

**Current work order: build and qualify the complete archive/retirement path,
while leaving the existing `.20` collector running and old A/B intact.**
[One connected implementation plan](BENCHMARK_72H_ARCHIVE_QUALIFICATION_2026_12_02.md).
At11:10p.m. Central, December2 (05:10UTC December3), the same B/epoch17
was ON with three fresh feeds and1,253,296 verified structured ACKs/609 pending.
PR304 has merged normally at`c0f73922`; its exact source/integration checks passed.

- [x] Identify actual limits: Supabase Pro has12GB provisioned/8GB included,
  spend cap initially ON; user approved64GB and usage overages. The cap is now
  disabled. At this earlier checkpoint the 64 GB resize awaited the cooldown. SQL was read/write. This is separate
  from code budgets. Hosted growth measured0.342GiB/hour over65min.
- [x] Implement offline bounded manifest paging, resumable real raw-v1 verification,
  protected new-series planning and capacity arithmetic with adversarial native
  PostgreSQL tests. A disabled version-pinned Storage reader also has bounded
  HTTP/cancellation tests. These tools grant no runtime or deletion authority.
- [x] PR305 qualification tools passed exact source/integration checks and merged
  normally at`28bef3b7`. The next generated retirement/replay milestone is under review.
- [x] User approved64GB disk and other usage overages; spend cap disabled and UI-confirmed.
- [x] The subsequent December 3 resize raised provisioned disk to 64 GB. See the current checkpoint above.
- [x] Create an isolated private versioned test bucket, exact2MiB limit and no
  automatic expiration. The later synthetic test used temporary scoped access; see the current checkpoint. No collector uses the bucket.
- [ ] Qualify actual hosted object revision/access guarantees, full readback and
  exact-target retirement for the new series. Existing watch raw archive and
  retirement are disabled; structured ACKs do not close that gap.
- [ ] Bound shared outbox/core payload retention, scalable controller custody,
  and collector-preserving adoption. Raw DROP alone does not bound total disk.
- [ ] Prove complete A→B→fresh A with successor quotes and archive-only replay,
  then qualify representative72h volumes and eventually the full timed legs.

Conservative two-new-window growth at the historical rate, keeping the actual
10GiB reserve and taking no early DROP credit, needs about67.3GiB free versus
64.8GiB sampled: about2.5GiB short before extra bursts. This is a projection,
not current capacity acceptance. The old protected slot cannot be reused;
`pp-live-pp-benchmark-cycle-01` is an **offline candidate** separate series.
No new live origin, role, collection, deletion or migration was activated.
The approved spend-cap change and empty qualification bucket do not enable retirement.

## December 2, 2026 — Collection recovery and inventory growth

**Collection is ON on 4 GB PP Benchmark release `.20`.** Exact source
`0d22323f`, controller `20760890`, CD 46970126418. At **23:37:26 UTC / 5:37 p.m.
Central**, the same B/epoch17/actor had a valid renewing lease, all three feeds
fresh, 783,156 verified ACKs and 12 pending in the cached observation. A and all
20 historical generations remain retained; raw retirement is OFF. Production is unchanged.

- [x] Actual current-size recovery and separate restoration passed, followed by
  exact controller installation, CI and normal CD acceptance.
- [x] Dashboard Polymarket market/bid/ask/sizes and three source event IDs match
  saved and hosted revisions; a later exact API sample also passed hosted readback.
- [x] Same session passed a **78m6.962s** baseline-to-final check, 72 sampled lease
  advances and five market boundaries (two browser, three API observations).
- [x] Archive gained **109,353 verified ACKs**, averaging **23.27 records/s**.
  Sampled pending peaked at868 and ended169; oldest age peaked27.74s and ended4.02s.
- [x] New native ownership-transfer regression passed locally and exact source
  CI. Available logs show three writer-lock renewal refusals and21 unavailable
  episodes followed by running; no per-request HTTP409 pairing is claimed.
- [x] Grafana ACK/lag and SQL/I/O charts update; Supabase scrape health is1.
  Paired storage/resource observations and explicit coverage gaps are saved.
- [x] Final documentation CI passed and
  [PR #304](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/304) merged at`c0f73922`.
  This test/evidence PR needs no deployment or collector interruption.
- [ ] Continue sustained acceptance beyond the previous **~7h26** failure horizon;
  qualify representative72-hour growth, recovery and retirement separately.
- [ ] Qualify a named Benchmark operator CPU profile offline if sustained pressure
  warrants it. No collection-preserving quota adoption route is currently qualified;
  keep the live epoch17 profile unchanged.

The final five-second sample had **2.64GiB host RAM available**, no observed
swap/OOM, and operator usage at its **0.25CPU quota** (98% of scheduling periods
throttled). This identifies limited CPU headroom, not a proven historical cause.
Database growth was0.394GiB/hour over49.98min, with64.80GiB filesystem available;
constant-rate72-hour arithmetic is not capacity acceptance. The prior.17 session
ran07:01→14:27UTC before its first stop;77min was an acceptance checkpoint.
The real Polymarket receipt gap15:09:47→22:02:20UTC remains missing, not backfilled.
The earliest quote's receipt-to-browser latency remains separate from exact sampled
quote/readback matches. See [acceptance evidence and limitations](evidence/benchmark-20-sustained-acceptance-2026-12-02.json).

Use the [recovery workstream](BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md)
for contracts, actual timings, evidence links and the
[historical checkpoint journal](BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md#historical-december-2-recovery-checkpoints).
The [live checklist](../MILESTONES.md) tracks individual changes; the plan map
below retains the dashboard, history and deterministic replay workstreams.

## December 2, 2026 — Market layout and collection-preserving updates

**Latest operational update: collector OFF again; renewal repair under qualification.**
The earlier recovery below lasted until **09:09:57 Central /15:09:57 UTC**.
A second renewal HTTP409 again held subsequent watch ticks; the last confirmed
lease expired at15:09:47.838UTC. Ownership returned false in4.737ms, then the
session stopped. This repeats the renewal-control failure, not an observed
2-second ownership timeout. Same B is retained at epoch16; no deployment caused
the stop. The internal reason for the HTTP409 remains unknown.
[Second-stop evidence](evidence/benchmark-second-renewal-stop-2026-12-02.json).

The narrow repair retries fresh after renewal HTTP409 on a later timer tick.
It never claims renewal succeeded, clears OFF/failure, changes expiry, or
bypasses exact ownership/capacity checks. Persistent failure still expires and
fences collection. Local21tests passed with zero skips (1.846s). The successor also adds
allowlisted renewal phase/reason/timing logs;66 focused control/nativePG tests
passed with zero skips (10.885s). These logs are not retroactive evidence of the
internal409 cause. Exact CI, reviewed adoption and live proof remain pending. Do not blindly cycle unchanged
.17 again or treat the separate automatic-recovery prototype as deployed.

**Earlier recovery:** at08:44:11Central /14:44:11UTC the established controls
resumed the same B/epoch15. Production-OFF proof was refreshed; no deployment ran.
At14:47:10UTC it was ON with new saved and archived quotes. The approximately
17-minute gap before that recovery is real; its ON evidence is historical.
[Recovery evidence](evidence/benchmark-existing-watch-recovery-2026-12-02.json).

**Incident: unexpected collector OFF after lease loss.** At
**08:27:02 Central /14:27:02 UTC**, the .17 collector stopped with
`ownership.lease_lost`. Before that, a host renewal request returned HTTP 409;
`watch_service` recorded its intent as held/HTTPError and stopped renewing.
The final ownership read returned false in 2.314 ms when the lease expired, not a
2 s deadline timeout. Operator and PostgreSQL containers remained running with
zero restarts/OOM. The dashboard continued sending snapshots, truthfully marked
collector_off. After-stop checks found zero pending and 70.4 GB filesystem free;
they do not establish the internal reason for the earlier 409. No UI deployment
or collector command was issued during this period. Do not describe the current
collector as ON based on the incident snapshot alone; the later recovery
proof above establishes its subsequent state.
[Stop evidence](evidence/benchmark-renewal-stop-2026-12-02.json).

**Parallel CI repair:** CI Preprod46910261254 timed out during checkout before
its report producer ran. Create an honest BLOCKED fallback outside the checkout,
then preserve the authoritative qualification result and uploader failure policy.
The9-minute CI job reserves time with bounded4/1/2-minute checkout/setup/check
steps; no runtime/release guard changes.31 qualification tests and7 shell cases
pass locally. Trusted-main PR#299 merged atf38745bd after exact source CI and
Verified merge candidate passed. Preprod copy is in#298. workflow_run uses main
controls; a real post-merge artifact remains pending.
[CI evidence](evidence/preprod-ci-missing-report-2026-12-02.json).

Parallel lanes: a separate agent is implementing/testing bounded automatic
recovery, with explicit OFF/source pauses preserved and fresh ownership,
capacity/archive/admission proof required. Grafana is notification, not ON
authority. Retry limits, cooldown and backoff/jitter must prevent a restart loop;
unknown or integrity/storage holds remain fail-closed. This is not yet deployed.

Investigate the alert/renewal failure separately from the small
Market layout correction. Grafana's provisioned stopped-while-requested rule
matches this state; the particular user notification remains unconfirmed behind
the trial-plan notice. Preserve retained A/B, failure evidence, ownership checks
and existing budgets; do not blindly acknowledge/rearm or relax a guard.

User direction: preserve the Benchmark dashboard's current layout. Compare the
legacy dashboard for field placement; do not redesign the page. The current
runtime is **collector .17 with API-only .18**. At **08:01 Central  / 14:01 UTC**
an authenticated status read confirmed collection ON, same B/epoch13 and a
valid lease, with no session failure. At 08:20 Central the real browser showed
current book data, all three references and a changing live baseline.

- [x] Compare legacy `backend/app/dashboard.html` with the deployed Benchmark.
  Legacy put research decisions beside the main forecast. Benchmark moved them
  under Models. Its live baseline showed 61.8%/38.2%, then 62.3%/37.7%; the venue
  book independently showed 70¢ bid / 71¢ ask. These are different measurements.
- [x] Prepare the minimal correction: move the existing Decision, Decision to
  buy, Suggested lean, Research hold, next-15m ensemble and two AI fields into
  the Market forecast card after Last saved prediction. Preserve IDs, existing
  cards/grid/styles, Models inventory, all feeds and polling schedules. Legacy
  source remains unchanged. Unavailable ensemble and disabled paid AI remain
  explicit; no synthetic signals or new AI calls.
- [x] Fix display evidence guards: reject missing/invalid/future/stale ensemble
  timestamps and wrong-market models; do not invent HOLD_DOWN from an absent
  probability. This changes display eligibility, not calculations or storage.
- [x] Pass three required Chromium cases with zero skips (12.625s), including
  decision placement, 390 px width, paired 50/50 SSE update within five seconds,
  saved abstention preservation, stale clearing and rollover. Three Node
  contract tests passed. Exact source CI/integration and live adoption follow.
- [ ] Merge after required checks, then use the existing API-only replacement
  procedure. Verify unchanged collector/PostgreSQL/archive identities, valid
  owner/lease and advancing collection/ACKs before and after. Inspect the real
  deployed Market page. Do not run full CD against the armed watch.
- [ ] Measure the baseline's complete input path during a delayed sample.
  It is our Coinbase-price/official-target/time/volatility calculation, not a
  mirror of Polymarket quotes. Coinbase currently reaches this calculation
  through database hydration (nominal 0.5 s), followed by SSE (nominal 0.25 s).
  Saved calculations are nominally every 5 s. These are schedules, not guaranteed
  end-to-end latencies. Source delay, writer/SQL delay, scheduling and rounding
  must be distinguished. A direct Coinbase-to-live-state enhancement would
  require its own validated persistence-independent path and collector handoff.

The safeguard work is not a promise that every backend deployment is seamless:

- [x] Existing API-only update preserved collector, PostgreSQL, calculation,
  lifecycle, archive worker and writer identity during the .18 adoption below.
  Browser SSE reconnects are separate from upstream feed continuity.
- [x] Dedicated fresh ownership checks, bounded physical connections, atomic
  durable OFF before optional drain, bounded queues/backpressure, idempotent
  writes and full readback-before-ACK protect the current collection path.
  Critical ownership/storage failures still fence unsafe writes.
- [x] CPU parser optimization merged in #295 after exact source CI 46856501327
  and Verified merge candidate passed; about 25% lower parser-stage CPU in
  recorded replay, identical stored records. **Not deployed to collector.**
- [ ] Qualify sustained CPU headroom and safe collector/backend replacement.
  Full runtime/migration changes currently require separate qualification;
  they do not inherit API-only continuity. See the
  [continuous handoff plan](CONTINUOUS_COLLECTOR_HANDOFF.md) and
  [capability-confined updates](CAPABILITY_CONFINED_RUNTIME_UPDATES.md).
- [ ] Finish long-window retirement and archive-only query/replay qualification
  before claiming indefinite 72-hour A/B operation. Keep old A/B intact.

## December 2, 2026 — Benchmark .17 collecting; live acceptance in progress

Benchmark **v0.2.0-pp.benchmark.17** is deployed from exact source
`d5e188fa6a637baf8ba795651a8132bf03242fb5`. Source CI `46817392804`,
publication `46818422125` and CD Benchmark `46820820237` passed. Collection
was authenticated ON at **07:01:00.596 UTC**. By 07:07 UTC, the lifecycle
had selected **B**, generation `524e0b64-5679-4242-81f9-1a8551d6af6a`,
with a valid renewed lease. This is live collection evidence, not retirement
or a completed 72-hour rotation.

- [x] Merge restoration and ownership-control fixes, test-only ownership
  evidence (#275), and the Benchmark-only recovery contract (#284).
- [x] Qualify the actual **300-second** Benchmark recovery profile: two complete
  inventories matched in **150.552 s**; independent stock pre-migration service
  restoration passed in **56.836 s**. These are separate recovery cases.
  Legacy PP limits, the two-second ownership deadline and full integrity
  checks remain unchanged. Current-size headroom is not a 72-hour size proof.
- [x] Keep PostgreSQL at **1 GiB**, the same postmaster/container/volume and CPU
  quota, with zero kernel swap allowance. All 20 retained generations and
  the previous current A matched before live admission. No retained deletion.
- [x] Verify scoped archive authentication, SELECT-only reader restrictions
  and hidden foreign-origin rows; bind the proof to the accepted .17 image.
- [x] Refresh production OFF before admission, start structured sync and
  collection, then remove the temporary production SSH /32. Production's
  original rules are restored; production application settings did not change.
- [x] Verify fresh Coinbase, Robinhood and Polymarket WebSocket envelopes
  byte-for-byte against authenticated Supabase reads. Receipt-to-ACK samples
  were **4.153 s / 1.789 s / 1.791 s**, respectively; these are three samples,
  not latency percentiles. Collector ownership/lease remained valid across
  the readback at 07:07:26–07:07:30 UTC.
- [x] Open the real dashboard: at 07:09:51 UTC all three BTC references,
  WebSocket book, official target, countdown, live estimate and last saved
  prediction were visible. Coinbase was 1 s old; Polymarket book 0 s;
  Robinhood receipt 0 s. No A/B selector is shown on the user dashboard.
- [x] Read the same pinned 500 rows while B collects: **1.373 s** first
  observed and **3.161 s** repeat, including verification; both responses
  match the November 28 baseline byte-for-byte (**547,007 bytes**). These
  are Coinbase BTC reference events in retained local A, not 500 hosted
  book messages. Request-to-headers was 1.167 / 2.902 s, body transfer
  0.186 / 0.246 s, decode 0.006 / 0.004 s and verification 0.012 / 0.009 s.
  SQL/API/tunnel time overlaps before headers and is not isolated. This
  local-page pass does not justify a hosted RPC or prove archive-only reads.
- [x] Complete 121 resource samples over 07:05:26–07:15:26 UTC: same
  PostgreSQL/operator/API processes, minimum **2675.49 MiB available**,
  zero swap/OOM. Operator 0.25-CPU quota shows 94.274 s CPU-full PSI over
  600 s; API 0.5 CPU shows 62.929 s. PostgreSQL's 1 GiB is mostly file
  cache, with reclaim and 0.962 s memory-full PSI. Fresh ACKs succeeded
  during measured pressure. These counters do not isolate each query
  phase or establish the historical ownership timeout's cause; no live
  quota/cache changes were made.
- [x] Cross the earlier 77m25s failure: final authenticated database check
  at **08:19:36.802 UTC**, **78m36.206s** after ON, still the same owner/B,
  valid lease and no session error. All 68 sampled statuses reported ON/running;
  15 native owner checks matched. B had **103,269 verified ACKs / 31 pending**,
  oldest 1.737 s. Sampling is not continuous proof of zero missed ticks.
  Collection is left ON. Actual 72-hour retirement remains unqualified.
  At **08:22:09 UTC (81m09s)** a fresh post-threshold WebSocket quote again
  matched all **9,949 canonical bytes** in PostgreSQL and authenticated
  Supabase readback; receipt-to-ACK was **2.675 s**, same owner/valid lease.
- [x] Record the recovered load burst rather than calling it issue-free:
  pending peaked at **1,951**, oldest at **58.737 s**, returning to 109 / 2.066 s
  by 08:12. SQL-bracketed ACK rate averaged **22.415/s** against **22.419/s**
  arrivals. Coinbase provider age reached **44.808 s** despite fresh PP receipt
  times. Existing timing logs show local parser/dequeue/persistence delays as
  well as source-to-parser time; their separate maxima are not additive.
- [x] Observe resources across the threshold through 08:20 UTC: same processes,
  no cumulative swap/OOM counter increase, minimum **2672.48 MiB available**
  in the late 1,005 s sample. There is a 07:15–08:03 sampling gap. Operator
  saturated its 0.25-CPU quota during the burst (0.2472 cores / 97.1% periods
  throttled over 80 s), while the host retained CPU headroom. A separate
  20 s archive-worker sample averaged 0.1591 cores of its own 0.25 quota;
  increasing that worker's quota is not yet justified by this sample.
- [ ] Profile and qualify burst headroom, as specified below; this is a
  stability checkpoint with a recovered freshness/archiving excursion.
- [ ] Verify current Grafana panel values. The authenticated dashboard loads
  but its trial-ending plan notice covers the panels; no plan/billing changes
  were made. The notice states automatic Free downgrade at trial end.
  This does not prove a metrics-sender failure.

[Sanitized .17 acceptance evidence](evidence/benchmark-17-live-acceptance-2026-12-02.json).
The prior checkpoint below is historical; its OFF status no longer describes
this installed release.

### Burst containment and CPU baseline — new measured scope

AWS `GetInstance` confirms **2 vCPUs, 4 GiB RAM, 80 GiB SSD**, bundle
`medium_3_0` in `us-east-2`. At 08:41:57 UTC Docker and kernel still agreed
on the operator's **0.25-CPU** cap, with the same .17 process/image/source.
The upgraded VM does not automatically change that service cap.
[Recorded AWS metrics](evidence/benchmark-aws-cpu-baseline-2026-12-02.json)
show five-minute live CPU averages mostly 40–52% and burst balance declining
from **99.599% at 07:00** to **91.034% at 08:45 UTC**. Credits were not exhausted.
This bundle's published sustainable baseline is **20%**, averaged across its
vCPUs ([AWS baseline documentation](https://docs.aws.amazon.com/lightsail/latest/userguide/baseline-cpu-performance.html)).
A short spare-CPU measurement therefore does not prove 72-hour sustainability;
the observed credit decline is not an exact future exhaustion forecast.

A read-only follow-up requested at **09:48 UTC** returned 13 five-minute
points per metric, through 09:45: burst capacity fell **91.034% → 86.226%**
from 08:45 to 09:45, while CPU averages were about 40–46%. The final CPU bucket
may be partial. Credits remain available, but consumption continues. No
hardware, billing or quota change was made. [Follow-up](evidence/benchmark-aws-cpu-followup-2026-12-02.json).

The selected containment work keeps the existing VM and Docker while measuring
three independent lanes: collector processing/SQL overhead, archive verified-page
throughput, and dashboard hydration/publication overhead. The persisted outbox
already absorbed the observed burst without discarded records and then drained.
Do not duplicate canonical collectors or add a web load balancer to solve a
single ingestion bottleneck. Per-source backpressure, canonical event identity,
source-age reporting and full readback-before-ACK remain required.

The actual feed path **already retains one checked PostgreSQL connection per
live writer with a fresh transaction per event** (`feed_writer._Session`).
A generic `SessionBudget.open()` reading alone does not describe this route.
Any further write reuse or batching must measure the executed path and share
the existing operator's six physical app slots (four retained, two transient),
with calculation's two slots separate; no duplicate pools or cached ownership
proofs. In parallel, profile avoidable API/background work before increasing
whole-instance load. No live quotas or collector code changed in this milestone.

### Background dashboard subscription containment

The browser already avoids hidden-tab fetches, but its native EventSource
previously remained connected. Close that stream while hidden and open one
fresh stream when visible. Ignore queued callbacks from the replaced connection;
retain foreground delivery cadence, source staleness, independent persistence
counters and pending target clearing on a new market. No backend fanout or
collector/database changes are included.

A real Chromium loopback regression proves hidden socket closure, no requests
across the five-second HTTP fallback, new-market snapshot on return, stale
reference labeling and a fresh unsaved quote within five seconds without
advancing saved/archive counts. Root passed both mandatory browser cases with
**zero skips in 9.091 s** and all 14 release-package checks. CI now requires the
existing private feed-controls test and this visibility test; missing browser
or skipped cases fail that job.

Generated four-second Uvicorn samples averaged **0.01576 cores** for one visible
stream versus **0.03055** for three. Closing two unused streams therefore models
about **0.01479 cores** of savings here, not the whole observed live API cost.
Live CPU savings remain unmeasured. The API-only adoption passed below.
[Evidence](evidence/benchmark-dashboard-background-stream-2026-12-02.json).

PR #293 merged at `6d06bf5` after source CI `46850829437` and the
Verified merge candidate passed. Merged-source CI `46852098838` and publication
`46853490867` passed for **v0.2.0-pp.benchmark.18**. Its API-only update
passed at **09:43:22–09:43:44 UTC**: the collector remains **.17**, same
operator/PostgreSQL/calculation/lifecycle containers, writer UUID, epoch 13,
B generation and migration ledger. Only API changed to image `e5add5c2…`.
Verified ACKs advanced **210,424 → 210,948** and latest outbox ID advanced
**871,793 → 872,282** during the operation. No collector OFF or full CD ran.
The separate helper was installed from the verified published candidate as
required by the existing API-only procedure; its imports remain bound to the
accepted .17 controller. Browser reconnect time and live CPU savings are not
quantified. At 09:44:25 UTC the real Chrome page showed lease ON, current
WebSocket book (one-sided bid correctly missing), official target, live estimate,
saved prediction and all three BTC references. [Adoption evidence](evidence/benchmark-api18-background-stream-adoption-2026-12-02.json).

### Disposable CPU allowance comparison

The next controlled test is [the generated CPU experiment](../../deploy/preprod/cpu_burst/README.md):
four fresh Linux fixtures in 0.25 / 0.5 / 0.5 / 0.25 order, using the exact
deployed .17 source, three retained feed writers, 1,951 initially pending rows,
and the same 200 normalized observations. Require exact logical raw/outbox
hash parity, fresh ownership checks under the unchanged two-second deadline,
actual kernel quota/memory/no-swap observations and owned cleanup. The
standalone GitHub-hosted job has no service credentials, ports or host access;
existing application CI and recovery budgets stay unchanged.

- [x] Execute all four Linux quota cases: run `46852459457` passed with
  identical raw/outbox records, all 200 events per case, three retained sessions,
  fresh ownership checks under 10 ms and proven owned cleanup. Trace used only
  **0.056–0.058 CPU cores**; three cases had no throttling and the final
  quarter-CPU case had one 776-us throttle. Live pressure was **not reproduced**.
  Native-to-commit p95 was 11.97 / 12.18 / 7.56 / 10.93 ms in trial order.
  No consistent quota benefit is established; do not change live CPU from this
  result. [Linux evidence](evidence/benchmark-linux-cpu-comparison-2026-12-02.json).
- [ ] Combine the isolated result with live full-feed load and Lightsail credit
  trend before qualifying any collector quota change. A live quota change is not
  qualified by an offline result alone; retain the normal deployment gates.
- [x] Adopt the merged dashboard change through the API-only path; the
  protected service/writer/schema identity gate and progress checks passed.
  Independent postflight at **09:46:32 UTC** also matched the original .17
  archive worker ID/image, running with zero restarts. Same writer/B remained
  ON with **214,150 verified ACKs / 26 pending / oldest 1.700 s**. All three
  provider and receipt ages were below two seconds; sealed A had zero pending.

The fixture excludes vendor parsing/network, archive ACKs, dashboard and model
concurrency. It measures a bounded persistence path, not 72-hour capacity or
the historical incident's cause. Adding a web load balancer would distribute
dashboard requests, but does not itself increase this single writer's capacity.

### Full-book CPU candidate — measured offline, collector not updated

Replay genuine stored October 23 Coinbase ticker and Polymarket US WebSocket
messages through exact .17 parsing and private PostgreSQL17. Polymarket books
averaged **7,819 JSON bytes / 99 levels**; plain parse/pre-display thread CPU
averaged **1.18–1.20 ms/book**, versus **0.025–0.027 ms** for Coinbase tickers.
This replay preserves stored JSON content, not original venue wire whitespace.
It excludes live network/TLS, December traffic mix, Linux quotas and concurrency.
[Baseline](evidence/benchmark-recorded-vendor-cpu-baseline-2026-12-02.json).

The timestamped WebSocket path computed a receipt-based BBO ID and immediately
replaced it with the stable venue-book ID. Construct only the final ID after
existing validation. REST defaults and missing-source-time fallback retain their
previous IDs. In **baseline/candidate/candidate/baseline** order, parse thread
CPU averaged **1.1975 → 0.8936 ms/book (25.37%)**, saving about 0.304 ms/book on
this corpus. All four fresh databases had identical complete raw/outbox rows,
including IDs, payloads, provenance, times and hashes (301 rows with metadata).
Root passed **28 contract/display/reconnect/live-source/native continuity tests**
in 2.708 s. [Candidate evidence](evidence/benchmark-websocket-final-id-cpu-2026-12-02.json).

This is a parser-stage improvement, not a whole-platform CPU saving or a proven
fix for December's burst. The live collector stays on .17; no full CD, collector
restart, quota change, raw retirement or 100-row activation accompanies it.
Exact CI/integration and a qualified preserving collector adoption remain gates.

A bounded read-only **09:56:18–38 UTC** check retained the same API/operator
processes. API averaged 0.1802 cores at its 0.5 cap; operator 0.1552 at 0.25, with
68/200 throttled periods. Host was 59.32% idle; no memory-limit events. Three API
inbound sockets do not prove three SSE viewers. The difference between cgroup
CPU and persistent-thread endpoint totals is unattributed; transient health
checks are a candidate, not an established cause. These observations do not
justify moving feeds outside Docker or launching a new paid service.

The watch stayed ON at **09:17:44 UTC (2h16m43s after admission)**, same B/owner,
177,607 verified ACKs, 19 pending, oldest 1.061 s; all three PP receipt ages were
below one second. Source timestamps remain separately reported. Neither the
inactive batch option merged in #292 (`1a93edd`) nor this UI candidate changed
the running .17 collector.

### Executed-path checks: avoid repeating fixes already deployed

A native PostgreSQL 17 replay of the actual .17 Coinbase session confirmed
**one retained connection for 200 separate committed transactions**, with exact
raw identity/value and outbox-hash parity. Forcing a new connection per tick is
slower, but that counterfactual is not the deployed route. With 1,951 synthetic
rows already pending, the local admission count increased by about 0.26 ms;
commit time stayed small. Eight ownership/rollback/replay/budget regressions
passed. These local fixtures omit full concurrent source/archival load and do
not explain the live multi-second delay by themselves.
[Native write evidence](evidence/benchmark-native-write-baseline-2026-12-02.json).
Monitoring already reads verified-ACK checkpoints and uses the partial pending
index; do not add a redundant counter or pool. Continue with a controlled
three-source Linux CPU-quota comparison and measured background-load reduction.

### Next bounded performance qualification

1. Use the existing Coinbase recv/parser/queue/save timing summaries with exact
   source and receipt time. Qualify a **Benchmark-only 0.25 versus 0.5 operator
   CPU** comparison using identical three-feed bursts, preserving source IDs,
   ownership deadlines, writer integrity and archive limits. The deployed
   controller has no audited operator CPU updater; do not manually alter the
   live quota or imply this experiment has run.
2. Measure archive local preparation, hosted import, independent authenticated
   readback and local ACK separately. The observed 200-page recovery segment
   ACKed 9,650 rows; 142 pages reached the 50-row ceiling, page p50/p95 were
   1.407/1.834 s, with no retry/hold. A 50-row ceiling is not a Supabase server
   limit, but larger pages may hit the unchanged **256 KiB** byte ceiling.
   Implement the **inactive, exact-watch-only 50 versus 100 row** experiment with
   packed-byte, retry, revision and complete readback/ACK tests. Keep nonwatch
   recurring 50, one-shot 25, request/time/byte limits and 10k guard unchanged.
   Qualify complete verified cycles; no RPC, skipped readback or broad cap raise.
3. Preserve source-bound component ownership for any later rollout. There is
   currently no independent archive-worker code-swap workflow for a different
   image while the accepted collector stays live. Offline qualification does
   not authorize manual image replacement or a second archive writer.

### Inactive archive-page experiment: offline evidence

The explicit `TRADEBOT_PP_WATCH_PAGE_100=true` option is restricted to the exact
Benchmark watch recurring/revision-retaining/synchronized/session-reusing
profile. The normal deployment overlay does not set it; default pages stay 50
and one-shot pages 25. The same named scope is checked at scheduling, import and
independent readback. Generic `DrainLimits` still rejects values above 50.

Root reran **51 focused tests with zero skips**, including actual local
PostgreSQL 17 databases, complete 101-record readback, mutable-price revisions
across the page boundary and corruption at returned row 98. The committed remote
copy survives while local ACKs remain zero; ordinary replay then ACKs each
record exactly once. The tracked native test is reproducible when PG17 binaries
are available; ordinary CI can explicitly skip that fixture when they are absent.

An alternating 50/100/100/50 comparison of 1,200 identical synthetic records used
**25/17/17/25 verified pages**, elapsed **1.962/1.927/1.920/1.981 s**, maximum
**261,917 bytes** per page. Individual-page p95 rose from about 0.099 s to
0.135–0.142 s; total local elapsed improved only about **2.4%**. Nine nonfinal
candidate pages were byte-limited. The supervisor's between-page sleep and WAN
latency were excluded. This is a test lever, not a live Supabase performance win;
it does not justify activation or remove the four-second per-operation limit.
[Experiment evidence](evidence/benchmark-watch-page-experiment-2026-12-02.json).

### Gate before indefinite 72-hour rotation

The current watch has sealed A and collecting B. Raw retirement remains OFF.
At `B.started_at + 72 hours`, an occupied, nonretired watch A causes
`other_slot_not_retired`: collection is disabled and its lease cleared while
both generations are preserved. The catalog records B started
**December 2 at 07:01:06.661753 UTC**, reaching 72-hour age **December 5 at
07:01:06.661753 UTC**. A space-triggered action or resource guard can act earlier.
The 20 retained generations of other origins do not consume these watch slots.

Before enabling recurring retirement, finish the linked
[long-window qualification](LONG_WINDOW_QUALIFICATION.md): complete real-scale
raw and structured readback under concurrent collection; stable hosted versions
and permissions through local removal; identical normalized history and saved
predictions from cold storage; deterministic replay using exact decision-time
inputs; disk budgeting for acknowledged outbox, protected inputs, predictions
and deduplication records that remain after a raw partition is removed.
The generated 195-page resumable test is offline evidence, not live removal
permission. The earlier hosted 500-envelope test (3.852 / 2.715 s) and this
local 500-row pass support retaining the present query path; an RPC is not
justified without a representative slow cold read and avoidable round-trip cost.

## December 1, 2026 — Dashboard restored; memory profile in qualification

### Latest operational checkpoint

Benchmark PostgreSQL now has the qualified **1 GiB** limit. Its container,
postmaster, volume and CPU quota stayed unchanged, kernel swap allowance is
zero, and all **20 retained generations plus current A** matched full
fingerprints after migration and after service restoration. The latest
preservation capture is `2026-12-02T05:02:33.487697Z`. Old A and B remain intact.
Installed application `.14` is restored in generated mode; **collection is OFF**.

- [x] Qualify and publish the exact memory candidate: #272, merged source
  `0f24a01`, successful exact CI `46806843303`, release `.16`.
- [x] Apply the guarded, OFF-only memory profile without recreating PostgreSQL.
  Docker's declared no-swap limit initially disagreed with its kernel setting;
  an ownership-checked same-value Docker update converged the setting before
  the stock migration accepted it. No direct kernel override was used.
- [x] Complete both independent full inventory reads: **148.852 seconds** under
  the original **180-second** recovery budget. This leaves **31.148 seconds**
  overall and less useful scan headroom after the internal cleanup reserve.
- [x] Diagnose service restoration separately: API readiness preceded operator
  readiness. The initial restoration failed honestly and fenced services;
  a bounded retry of the existing generated-route readiness checks restored
  the original services in **63.684 seconds**. This is a separate corrected
  restoration, not a retroactive pass of the initial attempt.
- [x] Run controlled ownership tests outside Benchmark: relation locks and
  delayed event-loop delivery produce distinct failure signatures. CPU/GIL
  stress can fence startup; CPU-only stress did not reproduce that result.
  These tests do not establish the cause of the historical `.14` incident.
- [x] Merge restoration regression #283. Candidate .17 is published.
- [x] Merge #284 for a **Benchmark-only 300-second recovery profile**, including its
  transport, job and evidence contracts. Preserve legacy PP limits, the
  two-second ownership deadline, SQL limits and complete preservation checks.
  The 148.852-second result remains evidence for the original 180-second test.
- [x] Merge CI harness ordering (#282). Exact-source Linux qualification passed
  in 414.688 seconds under the unchanged 600-second budget, with every original
  suite and fresh default-quota fixture replacement verified.
- [x] Merge the test-only ownership evidence (#275).
- [ ] Deploy the qualified successor, recheck scoped archive access, obtain a
  fresh production-OFF receipt, and turn Benchmark collection back ON.
- [ ] While collecting, verify all three feeds, dashboard freshness, hosted
  acknowledgments and the pinned real 500-row history page; continue beyond
  the previous 77-minute failure before claiming sustained reliability.

[Sanitized operation evidence](evidence/benchmark-memory-recovery-2026-12-01.json)
separates the core rehearsal, initial restoration failure and corrected restore.
An [offline inventory study](evidence/benchmark-inventory-disposable-study-2026-12-01.json)
found a follow-up candidate: return bounded digest pages instead of individual
sorted fingerprints. Complete inventories matched at the current synthetic row
count and at 25% more rows, with median reductions of 13.25% and 20.01% on local
PostgreSQL. This is not a Benchmark speedup or 72-hour capacity proof; Linux,
restricted-role and cancellation/corruption qualification remain before rollout.
The outbox query already uses its primary-key index; row serialization and
hashing dominated the measured outbox work. Larger fetch sizes alone helped little.
The earlier checkpoint below records the state before these operations.

The 4 GB Benchmark VM is healthy on installed `.14`, with PostgreSQL and API
running, zero container restarts/OOM, and approximately 2.68 GiB host RAM
available at the check. Its live transition remains `generated_restored`:
**collection is OFF**. The old local SSH tunnel was absent; it has been reopened
and the [dashboard](http://127.0.0.1:18433/dashboard) visibly reports generated
data/OFF. Empty live fields are expected in this mode. A read of 500 saved
generated predictions returned HTTP 200 in 0.464 s; this is not live-history
acceptance or the pinned real-market page.

- [x] Recheck actual host/source/controller identity and reopen the private UI.
- [x] Implement an exact Benchmark-only PostgreSQL 1 GiB profile, defaulting
  to the unchanged 512 MiB contract elsewhere. The profile, existing container,
  no-swap setting, normalized Compose, live/archive routes and receipts are bound.
- [x] Implement dry-by-default OFF-only in-place migration with fresh complete
  preservation evidence, available-RAM guard and no automatic shrink/restart/ON.
- [ ] Complete independent review and exact-source Linux qualification, including
  a real generated PostgreSQL 512 MiB-to-1 GiB comparison in disposable CI.
  Independent review and an earlier PR-merge Linux case passed. The failing
  push case is now diagnosed: all identities and complete mount records matched;
  only the order of Docker's mount list changed. The candidate now compares
  complete, canonically ordered mount records (including multiplicity) in
  migration/recovery checks. Changed paths, volume names, permissions and other
  fields remain rejected. All 403 local controller tests passed (29 expected
  skips); actual Linux requalification and Benchmark migration remain pending.
- [ ] Capture fresh retained/current fingerprints, apply the qualified profile
  only to Benchmark and measure the same two complete recovery proofs under
  the unchanged 180 s budget. No VM quota has been changed yet.
- [ ] Deploy the qualified successor only after actual recovery passes, verify
  archive access, then start live collection and repeat the real 500-row page.

The new controller derives an exact two-field memory overlay in its protected
staging directory, outside immutable source archives. This permits inspection
of older source contexts without modifying their files. All other service
limits, SQL/role/temp-file limits, integrity checks and recovery deadlines stay
fixed. The package has 19 exact members: its expanded-code bound is 288 KiB
to accommodate the two new modules; compressed-code and source-identity bounds
remain unchanged. This package-size change is not a runtime timeout increase.

A crossed its 72-hour wall-age threshold while OFF. After legitimate admission
the lifecycle may immediately seal A and begin B. Do not reset A's timestamps
or delete its data to force another A window. Observe the actual fenced writer
and current generation. The
[ownership repair workstream](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md)
still owns this checkpoint; sustained and 72-hour retirement acceptance remain open.
Its [exact memory-profile runbook](../../deploy/preprod/BENCHMARK_PG_MEMORY.md)
records the guarded mutation and qualification procedure.

## November 28, 2026 — Shared reader merged; adoption held

[PR #270](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/270) merged as
`8dd3d5d2fd8f3fc1528674f8b465ba181c0949d1`. Exact merged CI 46164241634 and
release publication 46188030402 passed. Release `v0.2.0-pp.benchmark.15`
contains the persistent private reader described below, but **has not been
deployed**. Its controller rebuild exactly matches the installed controller.
The two-second ownership deadline and all container quotas remain unchanged.

- [x] Pass native Linux PostgreSQL qualification and publish the exact source.
- [x] Capture all 20 retained generations and frozen current A read-only.
  A has 315,557 raw records, 334,597 verified acknowledgments, zero pending,
  and outbox high-water ID 660,573. Retained hashes match the prior baseline.
- [x] Measure current-size recovery with the actual four-service fence and
  full preservation reads. The first complete inventory matched in 72.596 s;
  the second hit the internal deadline at 157.215 s elapsed under the unchanged
  180-second budget. The controller reserves time within that budget; this
  does not mean the entire 180 seconds elapsed. Recovery acceptance failed.
- [x] Restore the installed `.14` generated OFF profile using its supported
  transition at 22:00:23 UTC. PostgreSQL was not recreated; current A remained
  epoch 11/OFF with identical ACK/high-water counts and zero pending.
- [x] Recheck complete retained/current fingerprints after restoration:
  all 20 and current A match in 91.534 s, with zero pending and no live authority.
- [ ] Qualify a separate Benchmark-only PostgreSQL memory comparison before
  retrying adoption. The scan read 3.034 GiB and showed substantial cache
  refaults and I/O under the 512 MiB PostgreSQL cap, while host RAM remained
  available. A 1 GiB profile is a proposed experiment, not an applied fix.
- [ ] Once current-size recovery passes, deploy the shared reader normally,
  verify preservation and fresh archive access, then restart sustained checks.

No `.15` CD or live admission was dispatched. This recovery-cost blocker is
separate from `.14`'s ownership timeout; cache evidence does not prove the cause
of that earlier collector stop. Continue in the existing
[ownership repair plan](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md).
[Sanitized qualification and restoration evidence](evidence/benchmark-shared-reader-adoption-hold-2026-11-28.json)
keeps the failed gate separate from the successful OFF restoration.

## November 28, 2026 — Benchmark .14 sustained check failed

The collector stopped again. At **14:30:04.056 UTC / 8:30:04 a.m. CST**,
`.14` logged `ownership.timeout`, approximately **1 hour 17 minutes 25 seconds**
after admission. The four-hour and 24-hour checks have failed for this run;
the earlier short-market success below remains valid within its scope.

- [x] Verify actual operator status: failure unacknowledged, no explicit OFF,
  no expired lease, same running container with zero restarts. A is epoch 11/OFF,
  with no writer session or lease and zero pending structured records.
- [x] Capture the new timing diagnostic: 2,003.143 ms to the async deadline.
  Cumulative phases included admission 203.287 ms, connect 595.981 ms,
  environment validation 16.896 ms, query 85.105 ms, retry wait 334.640 ms,
  executor wait 7.585 ms, close 0.119 ms and worker-complete phase 759.531 ms.
  These accumulate across attempts; a completed callback is not evidence of a
  successful ownership result or the final callback's exact completion time.
- [x] Confirm the watch renewed authority through 14:31:53.290 UTC, beyond the
  timeout. It then held with `watch_collector_failure` rather than silently
  restarting the failed writer.
- [x] Align resource evidence: all container/process identities unchanged,
  at least 2,704 MiB available around the event, zero swap/OOM. Operator CPU
  pressure/throttling occurred under its unchanged **0.25-core quota**.
  This correlation supports a controlled scheduling experiment; it does not
  establish the exact cause of the deadline failure.
- [x] Confirm backlog drained to zero and all 41,874 saved WebSocket quotes
  are reported archived. Eight duplicate deliveries were counted separately.
- [ ] Reproduce mixed admission/retry and delayed event-loop delivery; compare
  reserved connection cost and operator CPU scheduling without relaxing fresh
  authority, the two-second deadline, or physical connection accounting.
- [ ] Select and qualify the smallest fix, then use the normal reviewed
  adoption path and restart four-hour acceptance from its new admission.
- [ ] Complete sustained and current-release A/B continuity before 72-hour work.

The [persistent private reader candidate](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md#persistent-private-reader-candidate--november-28)
is now implemented and under exact-source qualification. It shares one open
physical connection across ownership/status/preferences while taking a fresh
read-only transaction each time, prioritizes ownership, bounds optional reads,
and preserves physical-close accounting and the two-second guard. Native
PostgreSQL tests cover fresh OFF/UUID/expiry, contention, reconnect, failures,
cancellation and shutdown. Local callback median improved from 2.739 to 0.163 ms;
that excludes VM scheduling and is not a live result. Runtime deployment,
retained-data adoption and sustained acceptance remain pending. CPU limits
are unchanged to keep the connection comparison separate.

[AWS capacity check](evidence/benchmark-aws-capacity-2026-11-28.json) subsequently
confirmed 2 vCPUs, 4 GB RAM and an 80 GB disk in the existing Lightsail VM.
AWS status checks stayed healthy; burst capacity was 73.85% at 14:30 UTC.
The preceding five-minute CPU average was 42.48% (maximum 44.65%). These
coarse metrics do not explain a two-second delay, but show burst capacity
was not exhausted. The separate operator container still has a 0.25-core
ceiling. Qualify a controlled scheduling/headroom comparison on this VM;
no AWS upgrade, CPU quota or collection state was changed during the check.

[Incident evidence](evidence/benchmark-14-ownership-timeout-2026-11-28.json)
keeps the actual stop/status, renewal and resource records. Diagnosis made no
live changes and did not restart collection. Old A/B remain retained. The
[ownership repair workstream](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md) resumes
from this failure; `.14` is not a sustained-reliability acceptance.

## November 28, 2026 — Benchmark .14 recovery

Release `.14` is packaged from `9a6f61bdfcab294c9b8e833d926af6ed8f1ba27d`.
Exact merged CI 46145506694 and publication 46146029634 passed. Source
artifact SHA256 is `e6d1086beddb9ac411f8262274a964f7a83c7ecd3a481b88c91c73c76754cfa3`;
the installed controller is
`a8045102caaa2243e581ba1d3121bcf6d849ff27391caa2dc47a88e39c033f67`.
CD Benchmark 46146966462 passed preflight and generated acceptance. All three
feeds resumed on the same A at **13:12:39 UTC (7:12 a.m. CST)**, epoch 10.
The prior collection gap remains recorded; this is a new sustained observation,
not continuous operation since A was first created.

- [x] Merge ownership diagnostics/isolation #263 and preservation repairs
  #264, #265 and #266, with actual native/Linux CI.
- [x] Verify all 20 retained generations and current A's exact saved data.
  Before maintenance, A was `8b7c3058-c10c-4900-89c9-2d7569fca67d`, epoch 9/OFF,
  with 235,755 verified ACKs, zero pending and high-water ID 561373.
  All 20 retained fingerprints and the frozen A matched after deployment.
- [x] Complete the current-size quiesced recovery rehearsal in **151.904/180
  seconds**, leaving 28.096 seconds. This includes fencing the four genuine
  old application containers, PostgreSQL identity checks, two independent
  full 11-table/15-origin inventories and a real generated prediction anchor.
  Both inventories match. The installed old controller and PostgreSQL
  container/volume remained unchanged during that diagnostic.
- [x] Restore the old generated OFF profile, install/verify the new controller
  through its normal installer and restricted identity, and queue exact CD.
- [x] Complete generated CD, re-enter the same A and recheck retained data.
- [x] Verify new-image Supabase authentication/readback and admit all three
  feeds with fresh production-OFF proof. Match one fresh record from each
  feed to authenticated immutable Supabase history.
- [x] Repeat the pinned 500-row HTTP page while collecting: **1.801 seconds**,
  547,007 bytes, identical ordered IDs, values and response hash. These are
  500 local Coinbase history records, not a hosted write batch.
- [x] Match a new-market WebSocket quote through API snapshot, visible DOM,
  PostgreSQL commit completion and verified hosted ACK. Receipt-to-API was
  **5.560 ms**, commit completion **13.684 ms**, clock-bounded visible DOM
  **29.793–126.293 ms**, and ACK **963.258 ms**. This is the first quote
  observed by the browser for market 2997704. A separate bounded retained-log
  extraction confirmed the canonical first usable quote has that exact identity.
  Browser timing uses rendering opportunities,
  not optical measurement.
- [x] Observe the complete 13:15–13:30 UTC market: 3,430 dashboard SSE
  updates, all three feeds, no observed OFF/disconnect/wrong-market book;
  3,335/3,336 distinct WebSocket identities had visible DOM confirmation.
  One lacked a render confirmation; display coalescing is independent of saving.
  Successor market 3000662 arrived at +28.921 seconds, API +5.558 ms;
  its exact saved and immutable archived quote also matched.
- [ ] Complete four-hour observation, then 24 hours if healthy. The new observation starts at 13:12:39 UTC; its
  four-hour checkpoint is 17:12:39 UTC and 24-hour checkpoint is November 29
  at 13:12:39 UTC. These checkpoints are not collector stop commands.
- [ ] Qualify current-release three-feed A/B dashboard/history continuity;
  the 72-hour rollout remains deferred.

The earlier full inventory improved from 271.275 to 77.567 seconds, but those
single-pass measurements kept dashboard/calculation workload running. The
rehearsal above measured the actual fenced recovery sequence under its one
unchanged 180-second clock. Its two scans took approximately 67.24 and 62.56
seconds; stopping applications took approximately 21.54 seconds. This is
current-scale maintenance evidence, not a live-collection or 72-hour result.
Maintenance did not remove archive objects or historical partitions, change
role grants, or change production settings. Normal new-record archiving resumed
after admission. The [ownership repair plan](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md)
continues with live adoption and sustained observation.

[Actual recovery and short live evidence](evidence/benchmark-14-recovery-live-checkpoint-2026-11-28.json)
records the same-event joins and pinned page; the raw private logs and secret
mounts are excluded.

Resource counters show a separate capacity question: PostgreSQL still has a
512 MiB container cap on the 4 GiB VM. During each heavy verification scan it
read about 2.57 GB and experienced cache refaults/reclaim and I/O pressure,
with no OOM or swap. This does not establish the cause of the old collector
timeout. Any PostgreSQL memory comparison is a separate measured experiment;
this release keeps the existing quotas.

The first 581 seconds of post-admission resource samples had at least
2,677.7 MiB available, zero swap/OOM and no process/container identity drift.
The nine fresh SQL observations span 500 seconds: ACKs averaged **19.62 rows/s**
against 19.66 arrivals/s, pending 15 to 34, with a sampled peak of 55 and
oldest age at most 3.039 seconds. No sampled ACK interval was below 14 rows/s.
These short samples show a small backlog, not proof of long-run balance.
[Grafana ingestion was independently verified](evidence/benchmark-14-grafana-ingestion-2026-11-28.json)
through the signed-in browser: fresh sender/API/database/collector health,
three-feed ages, progressing ACKs and two successful Supabase scrapes. The
first-quote timing panels had no data in that five-minute view; use the
separate exact-event evidence above for those measurements.

Operator and API CPU-quota throttling is visible despite host RAM headroom;
PostgreSQL also experiences cache reclaim under its own cap. Counters alone
do not establish a collector stall. Compare quotas only in a later controlled
experiment after the current stability observation; no limits changed here.

## November 28, 2026 — Later ownership deadline failure; Benchmark OFF

The `.13` short-market acceptance below passed, but unattended collection
subsequently stopped at 09:51:04.539628 UTC with `ownership.timeout`.
At 10:17:52 UTC, the same A remained epoch 9/OFF with no writer session or
lease, 235,755 verified archive ACKs and zero pending. The dashboard at
10:15 showed all three feeds stale and no active market. No current-release
database A/B swap has run.

The last successful host renewal was 09:51:03.612437, granting expiry at
09:53:03.485334. The fatal ownership check occurred about 0.93 seconds after
that renewal while more than 118 seconds of lease authority remained. This
is not the status503-latched expiry fixed by #260. The watch subsequently
held with `watch_collector_failure`; explicit operator OFF was false.
API/operator/calculation/PostgreSQL container identities and starts matched
admission. The narrow 09:49–09:52 PostgreSQL log contained checkpoints but
no recorded SQL cancellation, connection-limit refusal or statement error.
A numeric WebSocket identifier containing `53300` was not a capacity error.

`ownership.timeout` currently represents either the global two-second async
check deadline or native SQLSTATE57014. Its elapsed path includes shared
executor scheduling, a private reader-slot wait, fresh connection/environment
validation, the ownership SELECT and physical close, with capacity backoff.
The recorded code does not identify which phase exceeded its allowance.
CPU scheduling, reader contention or query delay are hypotheses; no cause
is established. Do not lengthen the fence or trust cached ownership.

- [x] Verify the fresh browser OFF/stale state and bounded private status.
- [x] Capture actual runtime identity, valid preceding lease and safe backlog.
- [x] Independently review the ownership path and its diagnostic ambiguity.
- [x] Qualify offline phase diagnostics, failure reproductions and the first
  bounded worker-isolation repair in #263; retained-connection work remains
  conditional on real phase evidence.
- [ ] Qualify recovery and a fresh sustained run on the same VM.
- [ ] Then test the current three-feed release's actual A/B dashboard/query
  continuity; old live PP32 and disposable A/B tests are separate evidence.

The [ownership timeout repair and acceptance plan](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md)
sets the next order: timing diagnostics and native reproductions, a bounded
private-read repair selected from that evidence, qualified adoption, then a
four-hour and 24-hour observation before current-release A/B continuity.
Live adoption, sustained acceptance and the current-release A/B test remain
unperformed.

Implementation follow-up: the first offline candidate now isolates the
ownership worker and records timing phases while preserving fresh checks,
the two-second deadline and physical connection budgets. Tests reproduce
default-executor starvation, late native completion and delayed event-loop
delivery; none proves the exact 09:51 cause. It is not deployed. The bounded
read-only 10:48 UTC preservation preflight also hit SQLSTATE57014 at
19,000.576 ms on A's 235,755-row full digest. A's OFF epoch/count/pending/last-ID
were unchanged. No CD was dispatched; complete-origin digest pagination is
now a separate adoption prerequisite. [Preflight evidence](evidence/benchmark-235755-preservation-preflight-2026-11-28.json).
See the linked repair plan for scope.

PR [#263](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/263) merged
as `ca2e082fcb805895ffdec27115ad95cdade9677c` after head-source CI
46137125719 and PR CI 46137142740 passed. Local backend discovery passed
735 cases (67 environment skips); ten focused ownership tests include native
PostgreSQL, default-pool saturation, late native completion and delayed-loop
proof rejection. Continuous ownership checks are isolated; session activation
and durable OFF still use their existing executor paths. This is code/CI
acceptance, not a new live-run result. Complete-origin preservation at the
larger size remains the deployment prerequisite described in the
[local database plan](LOCAL_DATABASE_CONNECTION_BUDGET.md#complete-origin-preservation-at-larger-size).

PR [#264](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/264) merged
as `641a05273c6a8cda53d7a143b6dcaab5e2c2d808` after exact head source/PR CI
46139120541/46139124582 passed, including all three actual Linux-container
reader and cancellation cases. Merged source CI 46139787031 also passed.
The first real **complete** inventory at 11:25 UTC then failed earlier in
`raw.events`: its existing identity-fingerprint sort exhausted the unchanged
64 MiB PostgreSQL temporary-file limit after 6.318 seconds. The outbox cursor
was not reached, so it has no actual-VM timing result yet. Before and after,
A remained epoch 9/OFF, 235,755 ACKs, zero pending and high-water ID 561373.
The installed runtime/controller remained `.13`; no CD or re-arm occurred.
[Full preflight](evidence/benchmark-full-inventory-raw-sort-failure-2026-11-28.json) ·
[Native error classification](evidence/benchmark-full-inventory-raw-sort-error-2026-11-28.json).

The raw table contains 437,064 rows across all local generations and uses
`en_US.utf8` collation. The next scoped repair streams only existing identity
hashes to a bounded anonymous host-disk merge, reproduces the original sorted
1,024-row fold and checks the actual hash order against PostgreSQL's native
comparator. This avoids another global server sort without raising PostgreSQL
limits. It is being implemented and has not been qualified or deployed.
Its first offline qualification now reproduces the original temp spill and
matches the independent native digest on 437,064 generated identities. Local
controller 356 cases/18 skips, CI controls 58 cases and native ordering and
resource checks passed. Linux CI, actual complete-inventory timing, deployment
and sustained collection remain pending. No service was restarted to obtain
these results.

At 12:05–12:09 UTC, the complete read-only inventory from merged #265
(`6a24faa`) completed in **271.275 seconds**. It covered all 11 table entries
and 15 outbox origins; all 13 immutable prior-origin outbox proofs matched.
Current A remained OFF at epoch 9, with 235,755 verified ACKs, no pending rows
and the same high-water ID. This is preservation evidence, **not** deployment
qualification: normal CD's three inventories plus one extra outbox pass
project to 904.378 seconds, exceeding 600 seconds; two recovery inventories
alone project to 542.549 seconds, exceeding 180 seconds.

The measured costs select the next repair: raw-hash native-order checks took
135.420 seconds across 9,300 exchanges; all metadata order checks took
160.958 seconds. Fifteen separate outbox descriptor scans took 35.001 seconds,
and full-row page hashing took 45.889 seconds. Qualify one native ordered
metadata cursor and one complete all-origin descriptor snapshot, preserving
the original hash folds, exact counts, read-only snapshots and physical
reader cleanup. No query, role, temporary-file or controller limit is raised.
Re-measure the complete inventory before publication or deployment. No
collector restart or live recovery is claimed by the merged code.
[Actual full-inventory cost evidence](evidence/benchmark-full-inventory-cost-2026-11-28.json).

The smaller metadata candidate now streams native text order directly, with
JSON framing above a single sort. An independent generated PostgreSQL 17
fixture matched the original digest at 437,064 rows in 4.363 seconds; its
sort used 30,816 KiB on disk under the unchanged 64 MiB limit. Five native
ordering/snapshot cases include ICU numeric collation; twelve cursor and
deadline/resource cases passed. This is offline feasibility only, not VM
timing, a larger-volume guarantee or live acceptance.
[Native ordered-cursor evidence](evidence/benchmark-native-metadata-stream-2026-11-28.json).

The all-origin outbox candidate preserves the original full-row page digests
in one physical read-only snapshot. Native tests matched every approved origin,
including signed-ID extremes, ACK mutations and concurrent changes across
origins. A generated 560,492-row/15-origin fixture used one descriptor scan
and matched all original proofs in 2.041 seconds. Local combined controller
checks passed 360 cases (18 environment skips), and CI controls passed 58.
Linux container qualification and an actual source-pinned VM cost measurement
remain required; generated payload/ID spacing differs from Benchmark.
[Native all-origin evidence](evidence/benchmark-native-global-outbox-2026-11-28.json).

PR #266 head `01b3b79` then completed the actual same-data read-only full pass
at 12:17–12:19 UTC in **78.867 seconds**, matching all 11 prior table results
and all 15 outbox origins exactly. A's OFF epoch, ACK/pending counts and
high-water ID remained unchanged. Normal repeated inventory work projects
to 295.901 seconds, but recovery's two scans plus the existing 23-second
cleanup reservation already total 180.734 seconds before fencing/identity
work. Deployment therefore remains held. Full-row outbox hashing now consumes
53.629 seconds; additional work targets bounded transfer/session overhead.
Keep both complete recovery proofs and all existing budgets.
[Actual native-stream inventory](evidence/benchmark-native-stream-full-pass-2026-11-28.json).

The next candidate reuses one ordinary metadata connection with a new
read-only transaction per table; the catalog, outbox and restricted archive
reader remain separately serialized. Outbox hashing is deferred above the
native descriptor sort and fetched four pages at a time. Native tests prove
that the catalog and rejected unknown origins hash zero composites, while
each batch hashes exactly its returned rows. Original digests, signed-ID
page bounds, complete EOF and all deadlines remain unchanged. Independent
review, 364 local controller cases (21 environment skips) and 58 CI-control
cases passed; new Linux qualification and VM timing are still pending.
[Lazy hashing evidence](evidence/benchmark-native-lazy-outbox-2026-11-28.json).

No deployment, re-arm, deletion, permission change or production action was
performed for this incident check. Existing archive records remain intact;
this does not prove all source receipts during a failure were persisted.
The [local connection and scheduling plan](LOCAL_DATABASE_CONNECTION_BUDGET.md#residual-scheduling-diagnostic)
remains the active diagnostic lane. Preservation and long-window gates remain
as recorded below.
[Private status and renewal timeline](evidence/benchmark-0951-ownership-status-2026-11-28.json) ·
[Runtime and bounded log evidence](evidence/benchmark-0951-runtime-incident-2026-11-28.json).

## November 28, 2026 — Heartbeat recovery qualification

PR #260's narrow transient-status correction, the independent hydration
optimization (#258), adoption evidence (#259) and bounded fingerprint
correction (#261) are merged. Recovery successor `.13` passed from source
`4741ce097555648dbc903b1c8dae0c87152263bc`. It addresses the `.12`
pre-migration failure below. The source freeze was held through exact CD and
admission and is now released; running code remains pinned to the immutable
release. Reviewed controller:
`4c2ca0faaad058e559b043543602193a125ce71c4a6cec5cf9b2a8505f8bdc9a`.

- [x] Nine focused heartbeat regressions and independent review passed;
  controller suite ran 329 cases with 14 fixture/environment skips and no failures.
- [x] All scoped implementation and incident-evidence PRs merged.
- [x] Exact `.13` merged push CI 46121217434 and publication 46121710046.
  Verified source artifact SHA256:
  `9de7843b68954e78139f78700ef4eaeb309cc597e8f7035f2ac09334fe03b536`.
  The earlier `.12` CI 46119120905 and publication 46119634405 describe the
  failed precursor, not `.13` acceptance.
- [x] Normal `.13` Benchmark CD 46121823426 and generated acceptance passed.
  Same-A READY_OFF was independently verified at 07:42:31.789 UTC, epoch 7,
  98,058 verified ACKs and zero pending.
  Earlier `.12` CD
  46119749349 failed before the schema migrator or writer fence: preservation
  `_capture_prior_runtime` → `_ack_state` → `_outbox_evidence` exceeded the
  existing 64 MiB temporary-file limit while hashing 98,058 full watch-origin
  envelopes. Recovery left the prior generated runtime and database unchanged.
  The bounded correction is now supplied by #261 in `.13`; the limit was not raised.
- [x] Recover the same A with all 20 retained generations unchanged.
  Durable ON at 07:43:41.286164 UTC, epoch 8, same initial A.
  Resuming the same generation does not reset its creation-based 72-hour age;
  this continuous-uptime observation starts at the new admission.
- [x] Verify all three sources and authenticated archive revisions/ACKs.
- [x] Repeat the identical 500-row HTTP page during collection: 0.671619s including JSON decode,
  HTTP200, 500 local Coinbase reference rows, 547,007 bytes, same ordered IDs
  and value hashes as the `.11` pin. Writer epoch/session stayed enabled
  before/after and all three feeds ran. Browser rendering is outside this time.
  [Pinned HTTP proof](evidence/benchmark-recovery-history500-2026-11-28.json).
- [x] Observe the complete 07:45–08:00 market, its successor and tail to
  08:01:40 UTC. Same A/session/epoch 8 remained enabled. The watch stays ON.
  Two natural status503 ticks recovered on the next authenticated checks
  before the prior lease expired, with no new UUID/epoch or persistent hold.

The 07:45 first book arrived 9.741 seconds after market open; API publication
followed in 11.080 ms, PostgreSQL commit was observed at +33.427 ms and verified
Supabase ACK at +1.137974 s. The 08:00 successor first book arrived at +24.362 s;
API publication followed in 10.146 ms, commit observation at +22.797 ms and
verified ACK at +1.797316 s. Both matched browser/SQL/hosted values. Market
availability/discovery wait is separate from receipt-to-publication latency.

Across 3,340 distinct published canonical books in the full market, receipt
to API-state publication median was 66.544 ms, p95 169.777 ms and max 473.069 ms;
none exceeded five seconds. Browser arrival to matching two-frame DOM had
median 11.6 ms and p95 26.2 ms. One book was superseded before a same-ID render,
so 3,339 matched renders are not a count of every vendor message or saved row.
Cross-machine wall clocks are not a receipt-to-paint measurement.
[Browser and official-market observations](evidence/benchmark-recovery-browser-2026-11-28.json).

Natural status503 ticks at 07:56:02.884628 and 07:59:02.983406 recovered with
successful same-epoch renewals 16.983 and 15.819 seconds later, both before
previous expiry. Sixty renewals and zero held/controller-busy ticks were
observed. The temporary read error's underlying cause is still unknown;
this demonstrates resilience to that observed error, not its elimination.

The saved SQL bracket 07:44:53.509–08:00:11.330 covers the full market:
61 enabled samples over 917.821 seconds, 16,982 verified ACKs (18.50/s) versus
17,003 arrivals (18.53/s), pending 22→43 and peak 106. The longest sample gap
was 30.07 seconds; no continuous SQL observation or interpolation is claimed.
Final guarded state at 08:01:40 UTC remained epoch 8/original session, 117,705
verified ACKs and 39 pending. The dated lease timestamp is a historical check,
not future admission authority; verify current guarded state before acting.
[Release, ownership, archive and renewal evidence](evidence/benchmark-recovery-acceptance-2026-11-28.json).

Grafana's independently timed window observed archive rates about 18.67/s
against 18.71/s estimated arrivals, pending peak 106 and oldest age below
2.791 seconds. A backlog increase recovered to its prior level in 105 seconds;
the final dip fell to 19 pending by 08:01:26 but had not revisited its prior
10-record level. This is bounded observed lag, not proof of unlimited drain
capacity. At least 2,775,772 KiB host memory remained available, with zero
swap/OOM increments. A brief I/O/pressure peak still had visible updates and
max receipt-to-state latency 263 ms in that slice. CPU quota throttling remains
present; no RAM-stall cause is established by these samples.
[Combined Grafana evidence](evidence/benchmark-recovery-grafana-2026-11-28.json).

The earlier `.11` stop alert entered Pending at 06:43:30, Firing 06:44:30 and
email-provider delivery success at 06:44:37.111; inbox receipt is unverified.
The 15-second API/cache health sampler missed the transient private503.
[Actual stop alert receipt](evidence/benchmark-stop-alert-2026-11-28.json).

No large fingerprints or forced failures were run during collection.
Preservation evidence is timestamped at CD/admission, with current A's old
92,738 raw and 98,058 acknowledged outbox prefix and all 20 old generations
unchanged. No raw retirement, old 2 GB PP or production mutation occurred.

The preservation-query correction merged as PR #261 after exact checks and
independent review. Its one-statement per-origin
snapshot derives narrow ID-only min/max ranges, hashes complete rows inside
each range, then folds the same ordered page digests. It also replaces the
legacy five-origin truncation with an allowlist-length-plus-one denial sentinel.
The native 98,058-row fixture reproduced the old 64 MiB spill failure; the
replacement matched an independent streaming oracle and executed in 538.709 ms,
with zero temporary blocks and 96 indexed range loops.
[Native parity, resource and plan proof](evidence/benchmark-bounded-fingerprint-native-2026-11-28.json).
Production-sized rows
and SSH overhead make the stopped-host measurement a separate result.

The actual stopped Benchmark checked all 15 origins under 2 MiB work memory,
64 MiB temp limit and 19-second statement deadlines. All passed in 82.969
seconds including 16 separate SSH/psql calls. The slowest watch-origin call
was 16.059 seconds including SSH. Before and after, A remained epoch 7/OFF,
98,058 ACKed and zero pending. These times are not pure SQL execution, and
hashing remains linear in retained payload volume; no unlimited/72-hour
scalability claim follows. The exact `.13` controller/CD passed at this volume. Future retained growth
remains constrained by the unchanged statement and total deployment deadlines.
[All-origin read-only evidence](evidence/benchmark-bounded-all-origin-fingerprints-2026-11-28.json).

The existing native blocked-writer test displays the quote while the writer
is deliberately held, keeps the saved counter at zero, then commits exactly
one quote despite a duplicate and verifies its archive ACK. This is isolated
fault injection, not a failure deliberately introduced into the live watch.
[Native delayed-writer and ACK test](../../backend/tests/test_pp_initial_trial_drain.py).

The original `.11` failure below remains a failed sustained run. Offline
503 injection proved the correction's control flow; the two actual `.13`
503/recovered-renewal sequences above now additionally prove those observed
live recoveries. Their underlying status-read cause remains undiagnosed.
No raw retirement, 72-hour readiness or gap-free collector upgrade is implied.

## November 28, 2026 — Local connection-budget adoption

The user approved one Benchmark maintenance cutover for the reviewed
connection-budget fix. Current A and all 20 retained generations must remain
intact; production, the old 2 GB PP and raw retirement remain outside scope.

Release `.11` pins source `1b232c2`, exact CI 46115913377 and publication
46116368334. Its 449 non-document files and controller digest match reviewed
`.10` byte-for-byte. Merging the master-plan documentation had advanced the
branch, and the existing CD source-head guard refused `.10` before any stop
or deployment. Publishing the docs-inclusive immutable successor preserved
that guard and the same approved functional change.

The old `.7` writer then stopped independently before the maintenance OFF
command: its error was `ownership.timeout`, distinct from the earlier native
connection-cap refusal. Last source receipts were around 06:25:04 UTC, and
the browser observed OFF at 06:25:06.731. Explicit maintenance disarm/OFF
followed at 06:27:20.452. All 88,579 old outbox envelopes were independently
ACKed, zero pending, with 83,781 raw events frozen on the same current A.

Exact [CD 46116573223](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46116573223)
passed. The same A resumed at 06:35:27.900 UTC in epoch 6; all three sources
produced fresh records around 06:35:29. Independent readback matched their
local identities, canonical payload hashes and authenticated hosted immutable
revisions. The first new canonical WebSocket book was received at
06:35:31.464408 and archived at 06:35:33.787776. The old-to-new book receipt
gap was 627.356 seconds, including the independent old-writer stop before
maintenance. The browser's separately measured display gap was 627.276 seconds.

A genuine host-loopback `/history/market-events` HTTP request returned its
first page of 500 unique ordered
Coinbase reference events (candles and trades), 547,007 response bytes, in
0.683 seconds through body transfer and 0.689 seconds including JSON decode.
The same writer session stayed enabled before and after, with all three feeds
running. This is a local-A dashboard API page, not 500 Polymarket quotes or
a Supabase-only read; browser rendering is outside this timing. The earlier
pinned archive verifier remains a separate 3.852/2.715-second measurement.
[Live HTTP evidence](evidence/benchmark-budget-http-history500-2026-11-28.json).

- [x] Accept exact `.11` generated CD and unchanged retained fingerprints.
- [x] Re-enter the same current A and prove all three sources collecting.
- [x] Verify local/hosted immutable identities and sustained ACK/backlog.
- [x] Run a genuine 500-row dashboard HTTP read while collection continues.
- [x] Verify the reader login, role ceilings, secret mounts and repeated lease
  renewals; inspect the live browser layout and live-versus-saved labels.
- [ ] Finish the next market-boundary source/backlog and Grafana observation.
  **Blocked by a new stop:** the browser first observed OFF at 06:43:16.371 UTC.
  Durable inspection at 06:43:47.949 found epoch 7, no session/lease, zero
  pending and 98,058 verified ACKs. The `.11` failure is
  `ownership.lease_lost`, with explicit OFF false. This is distinct from the
  old `ownership.timeout` and native role-cap refusal. The renewal
  failure is diagnosed; no re-arm, second deployment or deletion occurred.

Final `.11` sampled throughput averaged 20.12 verified ACKs/s. Pending work
peaked at 109 records and 7.48 seconds age. All 9,479 newly produced envelopes
were verified and ACKed; the same A now contains 98,058 acknowledged envelopes,
zero pending. These successful writes do not make sustained acceptance pass.

The ACK count covers persisted outbox envelopes, not every live-display receipt.
The last archived WebSocket book was received at 06:43:15.098181; a different
book displayed at 06:43:15.200094 arrived after lease expiry. Robinhood likewise
had a later display receipt than its last archived event. These observations
do not establish lossless shutdown. Display and saving are deliberately
separate states; durable capture buffering remains an open handoff requirement.

The renewal journal explains this stop: the last renewal at 06:41:15.166854
set expiry to 06:43:15.166854. At 06:41:31.369854 a private authenticated
`GET /collector/status` returned HTTP 503. The host watch permanently latched
`held: HTTPError`; seven subsequent ticks returned held without attempting
renewal. The collector then stopped at the original database-clock expiry.
There were no observed controller-busy skips or replacement owners. The
underlying status-read exception is not typed in the deployed response, so
its cause remains unknown. This sequence is distinct from the earlier
connection refusal and old ownership timeout.

Over a separate 565.37-second cgroup interval, the operator's 0.25-CPU quota
accumulated 159.866 seconds throttled, with zero memory-full pressure/OOM.
PostgreSQL accumulated 1.587 seconds throttled and 0.140 seconds memory-full
pressure, zero OOM, with substantial file cache. These interval totals cannot
attribute a particular 503. Ample VM RAM does not exclude container CPU limits.
[Release, preservation, archive and failed sustained acceptance](evidence/benchmark-budget-release-acceptance-2026-11-28.json).

Independent browser/Grafana evidence confirms the stop was visible without
an SSE disconnect. The 15-second API/cache health sampler remained successful
and missed the transient private 503. Host available memory stayed above
2,793,224 KiB during 06:40–06:44:10, with no swap/OOM increments. Freshness
ages then grew after OFF; no next-market canonical capture was observed.
[Browser cutover](evidence/benchmark-budget-browser-cutover-2026-11-28.json) ·
[Stop and observability limits](evidence/benchmark-budget-stop-observability-2026-11-28.json).

Merged PR #260 allows only the pre-renew authenticated status HTTP 503
to be checked again on a fresh timer tick, while the original UUID/lease and
all ownership gates remain authoritative. It must not retry renew HTTP 409,
ignore auth/profile/worker drift, renew an expired lease or silently re-arm.
Offline controller regressions, independent review and exact-head CI passed.
Successor publication and live acceptance are still required.

The [complete connection budget](LOCAL_DATABASE_CONNECTION_BUDGET.md) and
[future collection-preserving handoff](CONTINUOUS_COLLECTOR_HANDOFF.md) are
separate mapped plans. The latter is an offline design, not an available
upgrade capability. The 72-hour retirement and physical reclamation gates
below remain open.

## November 27, 2026 — Sustained Benchmark collection and archive capacity

The user authorized continuous three-source Benchmark collection, continued
PostgreSQL/Supabase verification, the archive batching fix and preparation
for 72-hour A/B rotation. The previous .6 run is OFF, fully archived and
preserved. Start from its measured results below.

### Delivery checklist

Checked implementation items mean the scoped code and tests merged. Live
acceptance remains separate. At source `7bff42a`, exact CI passed and
[Benchmark .7 CD](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46110209884)
passed. PostgreSQL confirmed continuous collection ON at 11:08:18 p.m.
Central (05:08:18 UTC November 28), slot A, generation
`8b7c3058-c10c-4900-89c9-2d7569fca67d`. The archive worker is running and two
independent hosted reader slots passed while the writer was active. All 20
prior retained-generation fingerprints matched before admission. The clean
full-market measurement covered 11:15–11:30 p.m. Central; results and sampling
limits are recorded below.
[Admission and independent live readback](evidence/benchmark-continuous-watch-admission-2026-11-27.json).

State at the earlier checkpoint was the recovered `.7` collector with `.9`
API/UI, ON in epoch 4 on the same A; the November 28 checkpoint supersedes it. The API-only exchange preserved that running session.
The local role-capacity fault below was a readiness blocker while the
typed retry/diagnostics and reader-budget successor were qualified.

**Subsequent incident:** collection became durably OFF at 11:34:54 p.m.
Central, epoch 3, before any API build or exchange. PostgreSQL logged
`too many connections for role tradebot_app` immediately beforehand. The
supervisor reported `session.unclassified`; its grouped `selected_feeds`
task was absent from the diagnostic operation allowlist. API read-only
transactions use the same `tradebot_app` login as writers; setting READ ONLY
does not select the separate reader role. Local limits are app 8, reader 4,
lifecycle 3, migrator 2 and 20 total connections, three reserved. The exact
requester that reached the cap is unproved. Bounded connection admission,
reader separation and accurate failure diagnostics require qualification.
The successful quarter does not establish unattended readiness.

The incident resource sample had approximately 2.8 GiB host available RAM,
zero OOM kills and zero recent cgroup memory-pressure averages. Most of the
roughly 526 MB PostgreSQL cgroup usage was file cache, including 350 MB
inactive file pages. Usage near its 512 MiB cap alone does not prove a RAM
stall. The observed native failure concerns connection admission.

The live probe authenticated immutable revisions, envelope hashes and receipts
for all three sources. Mutable Coinbase `current_price` projections continue
advancing, so a historical revision must not be compared to the newest value.
Concurrent dashboard reads returned 50 local events in 171 ms and seven
predictions across local plus authenticated archive in 1,166 ms. Recent
unacknowledged predictions correctly reported archive-sync pending.

The watch uses two origin-scoped, non-superuser, non-bypass-RLS logins with
two connections each and no login expiry, supporting the authorized sustained
run. Credential rotation remains an operator procedure. Per-page structured
drain reselects pending generations by origin and prioritizes sealed A before
active B; admission alone binds the initial A. Actual multi-generation watch
rotation and raw retirement remain separate acceptance gates.

- [x] Three-source display, PostgreSQL persistence and authenticated Supabase
  readback passed in the bounded .6 run below.
- [x] Exact-byte archive packing and durable ACK counters merged (#245).
- [x] Feed controls, independent recovery and renewable watch supervision
  merged (#247, #248, #251).
- [x] Bounded telemetry queries and host-resource sender merged (#246).
- [x] Offline resumable long-window proof tests merged (#252).
- [x] Complete .7 deployment, preserve retained generations and admit the
  sustained three-feed watch.
- [x] Observe one full market: source progress, exact saved and
  hosted identities, arrivals versus ACKs and oldest pending age.
  Two telemetry gaps limit continuous-status claims; independent writer and
  browser evidence accompany the valid sampled interval below.
- [x] Verify .7 metrics arrive in the combined Grafana dashboard and confirm
  the independent Supabase scrape. Sender-health alert is Normal; full-market
  source/backlog alert behavior remains under observation.
- [x] Accept the merged compatible API-only update (#253), showing
  collector identity and progress survive an actual API container replacement.
- [x] Remove A/B slot and generation details from the product dashboard and
  fix the extra narrow grid column introduced by the rolling-window banner.
  Keep those operational signals in Grafana/private controls. Qualify the UI
  successor through the API-only deployment after the uninterrupted market.
- [x] Clarify the tick-responsive live estimate versus the periodic saved
  model snapshot. Trace actual publication timing without changing the model
  probabilities to mimic Polymarket prices or increasing persistence load blindly.
- [x] Qualify and deploy local database admission/reader separation and the
  typed capacity/explicit-OFF diagnostic corrections. Reprove actual HTTP
  history reads alongside collection without starving writer/control slots.
- [ ] Qualify combined-release A/B rotation and 72-hour storage reclamation,
  including hosted version guarantees and history after local payload removal.

Collector-code deployment handoff and production promotion remain later gates.
The short A/B tests and offline proof do not grant long-window deletion authority.

The [combined Grafana dashboard](https://heftychameleon632.grafana.net/d/jagbfc8/tokenbot-observability)
returned actual .7 host-sender data at 05:09 UTC, including heartbeat,
collector diagnostics, source preferences and BTC source ages. The separate
hosted Supabase scrape returned healthy. The new persisted infrastructure
alert was Normal; email-provider acceptance does not establish inbox delivery.

At approximately 11:20 p.m. Central the main agent independently reproduced
the crowded layout on fresh deployed HTML: the rolling-window banner occupied
a narrow extra grid column beside the market card. An older already-open page
still had the earlier layout. The matching official Polymarket US page for
`btc-updown-15m-2026-11-28-0515z` showed the same $59,730.66 target; its
countdown, BTC reference and UP/DOWN prices changed between observations.
These unsynchronized browser checks establish live matching-market behavior,
not exact feed latency. The UI agent owns removal and responsive verification.

### Deployed UI and API-only acceptance

The `.9` API component, source `9a1c2dd`, passed exact CI and publication and
was accepted at 11:43:27 p.m. Central. A genuinely new API image/container/PID
replaced the old one while operator/collector, PostgreSQL, calculation and
lifecycle IDs, PIDs and start times remained identical. Writer session and
epoch 4 stayed unchanged. During the 22.061-second observed exchange interval,
the latest outbox ID advanced 531 and verified ACKs increased 502.
[API-only receipt](evidence/benchmark-api-only-deployment-2026-11-27.json).

The browser recorded one reconnect episode with two failed attempts; old
event to first new SSE took 6.365 seconds and to a matching new DOM opportunity
6.370 seconds. Those are different events across an API interruption, not
same-quote receipt-to-paint latency. Collection continued. Main-agent IAB
verification after reload confirmed aligned cards, no A/B banner, all three
live reference prices, current market metadata and the separate saved snapshot.
Desktop 1280px and phone 390px browser checks passed with zero horizontal
overflow at the phone width. [UI, telemetry, source-control and alert evidence](evidence/benchmark-monitoring-ui-acceptance-2026-11-27.json).

The real earlier collector interruption exercised Grafana: Pending at
05:35:30 UTC, Alerting at 05:36:30, provider-reported successful email delivery
at 05:37:06 and Normal (missingseries) at 05:40:30. Independent SQL proved
recovery; the Normal state alone is not proof of health. Inbox receipt is
unverified. The brief sender-only drill proved its missing-heartbeat query and
automatic restoration, not an actual sender-alert state transition.

The recovered collector resumed at 11:39:48.704 p.m. Central on the same
generation with epoch 4 after a 294.096-second interruption. No connection cap,
permission or data change was used for recovery. The unchanged `.7` collector
remains vulnerable to the identified capacity fault; UI acceptance is separate
from that unresolved runtime readiness requirement.

All 60 same-quarter host samples retained at least 2,793,584 KiB available RAM,
with zero swap and OOM increments. Estimated systemwide full-memory stalls
totaled 138.39 ms across the sampled intervals. The slowest two quote
publications coincided with roughly 2.69 GiB available and only 0.0076% full
memory pressure in their host interval. No sustained RAM exhaustion was
observed; these samples cannot establish per-event causation.

Independent authenticated readbacks after the API exchange again matched
all three source revisions/receipts. Eight SQL samples over 99.7 seconds
kept epoch 4 and the original recovered session.
[Post-API storage and session proof](evidence/benchmark-post-api-three-source-readback-2026-11-27.json).

### Reference-field comparison with the official website

The official US 05:30 market page showed the same $59,777.02 target as the
new UI and the same one-sided state (UP ask 1 cent, other side unavailable).
In its final minute the website labeled the BTC display `60s avg`. This is
new observed UI behavior for a rule already recorded in the repository:
opening and closing official values average 60 BRTI publications in the
preceding minute and round to cents.
[Official crypto rules](https://docs.polymarket.us/faqs/crypto-faqs.md).

Our displayed reference selects the latest positive-tick one-second OHLC
`close` from asset-price history. The documented history schema exposes OHLC
and tick count, with zero-tick carry-forward buckets; it does not expose a
rolling mean or each publication inside a multi-tick bucket. Market terms
provide the official price to beat and, after resolution, settlement price.
No verified live rolling-average field was found. These differences are
data semantics, not automatically delivery delay.
[Asset-price schema](https://docs.polymarket.us/api-reference/oapi-schemas/asset-prices-schema.json)
and [market schema](https://docs.polymarket.us/api-reference/oapi-schemas/markets-schema.json).

A future separately labeled estimate must preserve exact decimals, receipt
cutoffs, gaps and revisions; require unambiguous genuine observations for all
60 source seconds; and compare both opening and closing results against
official resolved anchors before claiming method parity. Do not carry missing
prices forward or silently change deterministic inputs. No model/schema change
was made by this audit.
[Field provenance and qualification gates](evidence/benchmark-venue-reference-semantics-2026-11-27.json).

The saved calculation worker runs serially and sleeps five seconds after each
cycle (`backend/postgres/worker.py`); feature snapshots and predictions share
that cycle. FastAPI hydrates committed state every 0.5 seconds plus SQL time
and schedules RAM-stream publication every 0.25 seconds. A saved decision age
of three seconds can occur normally between cycles. The separate RAM live
estimate recomputes from the current reference price and latest valid feature
snapshot. Its values are model estimates, distinct from venue bid/ask prices.
The cited prediction timestamps `05:19:45.196364` and `05:19:45.225303` differ
by 28.939 ms, but `created_at` is assigned before the transaction commits;
that subtraction must not be reported as measured commit latency.

### Sustained market measurement

During market 2982855, 11:15–11:30 p.m. Central, 58 valid interior SQL samples
spanned 873.712 seconds. They measured 18,639 verified records and 18,627
arrivals: 21.333 versus 21.319 rows/s. Pending fell from 27 to 15, peaked
at 120 and reached a maximum oldest age of 3.132 seconds. One of two short
sub-14/s intervals grew backlog and recovered within 15.192 seconds. All 54
overlapping roughly minute-long samples exceeded 14/s; the lowest was
17.655/s. These are observed service rates, not maximum capacity.

There was one empty feed-preference snapshot at 05:24:02 UTC and one missing
SQL-window snapshot at 05:30:07. No OFF was observed, but the gaps preclude a
claim of complete status coverage. Valid boundary brackets put exact-900s
verified throughput between 20.710 and 21.423/s. The post-quarter independent
SQL check confirmed the original writer session, epoch 2 and renewed lease.
[Full sampled throughput and limits](evidence/benchmark-continuous-market-throughput-2026-11-27.json).

The first quote `ws-fab929…` matched the local raw hash, immutable hosted
revision, authenticated receipt and protected projection. Receipt to server
SSE snapshot was 8.324 ms; receipt to the post-commit observation was 12.312 ms;
the verified local archive ACK timestamp was 1,980.896 ms after receipt.
[Identical saved event](evidence/benchmark-continuous-first-quote-2026-11-27.json).
Across the browser capture, receipt to generated SSE had median 62.10 ms,
p95 146.90 ms and maximum 493.05 ms. Browser wall-clock skew prevents direct
receipt-to-paint subtraction. Its separately measured stream-receipt to
matching two-frame DOM opportunity was median 11.1 ms and p95 25.0 ms.

The subsequent guarded probe first hit a two-second local SQL timeout during
benchmark preparation. The captured exception did not identify the exact
statement; no production dashboard HTTP failure was observed. Nonexecuting
EXPLAIN showed the candidate selection query using bitmap scans and a sort.
An explicit inclusive generation/ID range used the existing
`outbox_generation_id` index. The revised probe completed twice without DDL.
[Local query plans](evidence/benchmark-history500-local-plans-2026-11-27.json).

Both genuine archived readbacks authenticated the same 500 records, IDs
325065–325564, 1,574,209 canonical bytes and SHA-256
`4d153ba286b950cb90ebc2521a5c2ac37655a4744e6d7ec81508447e805c37f1`.
The writer remained ON under the same session and epoch before/after each
fresh authenticated read-only session. Cache state was unmeasured.

| Timed component | First session | Repeat session |
| --- | ---: | ---: |
| Local preparation | 0.681 s | 0.195 s |
| Fresh hosted connection | 0.592 s | 0.324 s |
| Input validation | 0.692 s | 0.335 s |
| Client revision decode and integrity | 0.440 s | 0.406 s |
| Remaining SQL, transfer, driver and projection checks together | 1.417 s | 1.386 s |
| Final byte equality | 0.030 s | 0.070 s |
| End to end | **3.852 s** | **2.715 s** |

Both met four seconds; the first had only 148 ms headroom. These two samples
do not establish a latency percentile. Pure hosted SQL time was not measured
in this live probe, so do not invent a SQL/network split or subtract timings
from the older independent EXPLAIN. No RPC change is justified yet.
[Same-record timing evidence](evidence/benchmark-live-history500-2026-11-27.json).

The completed market contained 170 saved decisions, median spacing 5.093 s,
p95 5.252 s and maximum 5.898 s. Decision to application-created timestamp
had median 24.65 ms and p95 51.91 ms; transaction commit and first prediction
paint were unmeasured. [Cadence evidence](evidence/benchmark-saved-prediction-cadence-2026-11-27.json).

| Workstream | Owner | Required outcome |
| --- | --- | --- |
| Benchmark runtime | Acceptance agent | Qualify a continuous profile, enable the three feeds, preserve retained generations and show actual ON state |
| Archive capacity | History agent | Pack actual encoded pages within the existing byte ceiling, preserve full verification and measure throughput against identical records |
| Monitoring | Dashboard agent | Verify source freshness, collection progress, active A/B slot, ACK/backlog and resource metrics; identify and implement meaningful alert coverage |
| Readiness and roadmap | Main agent | Keep the measured results and unresolved 72-hour/production requirements in this checkpoint |

Confirm sustained archive throughput exceeds actual arrivals with margin.
The full-market baseline was 18.37 arriving rows/s and 17.08 verified/s.
Compare batching SQL/transfer/verification and exact stored identities under
collection. Retained A/B remain intact.

A prior PP32 trial proved two 30-minute windows with physical retirement and
successor collection. The new 4 GB three-feed release still needs its combined
rotation acceptance. A 72-hour window also needs a volume-aware verification
strategy: the old short-window readbacks took about 225 seconds against the
240-second budget. The current retirement proof also permits 192 requests
and 128 MiB total. At the .4 observed rate, a 72-hour slot projects about
4.57 million structured records, roughly 9,142 500-row pages, plus raw readback.
The raw physical partition alone projects about 10.13 GiB per slot; outbox,
other indexes, WAL and bloat are additional. These estimates do not establish
capacity. Long-window retirement requires separately resumable proof bound
to exact origin, sealed inventory and hosted versions, followed by fresh
authenticated checks before removal. The [two-database qualification](LONG_WINDOW_QUALIFICATION.md) exercised restart and coverage across 195 generated pages. Hosted inventory versioning and physical removal remain open.

Keep PP and production origins and credentials isolated. Verify duplicate
identity rules for any future combined PP/production research reader. The
Robinhood addition uses existing raw/protected-evidence tables and the existing
history archive. It does not activate new model inputs.

The user also authorized individual source pause/resume controls and deployments
that preserve collection. Source desired state must survive process restarts;
a source pause must affect only that source. Source failures need bounded
retry/recovery and stale-input reporting, with shared database/storage safety
handled explicitly. Alert freshness must distinguish a user-paused feed.

The current full CD implementation calls a writer fence and migrations.
Implement and test an independent compatible API/dashboard deployment path
that leaves collector ownership and processes intact. Collector-code changes
need a separately qualified staged handoff with duplicate protection and
continuity evidence. Report external feed outages or disk/database failures
honestly; these prevent an absolute availability guarantee.

Run the live observer and capture PostgreSQL commit and independent hosted
readback throughout collection. Report any source stalls, queue growth,
rotation failures and alert delivery gaps. Preserve each source's timestamp
meaning. Production promotion remains a later checkpoint after PP acceptance.

## November 27, 2026 — Three BTC feeds saved and displayed on Benchmark

Release .6, source d3088b2, passed exact CI and
[Benchmark CD 46103018334](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46103018334).
The bounded 150-second collection ran from approximately 9:35:30 p.m.
Central with Coinbase, Polymarket US and Robinhood enabled.

All 152 Robinhood v1 observations matched local PostgreSQL and an independent
authenticated Supabase reader, including original provider response text,
exact decimal price and sides, provider retrieval timestamp, event ID and
envelope hashes. The complete run drained 2,915 of 2,915 structured ACKs,
with zero pending and leases. First sampled drain was 7.52 s after durable
OFF confirmation. [All Robinhood readbacks](evidence/pp-robinhood-all-robinhood-readback-2026-11-27.json)
and [archive operations](evidence/pp-robinhood-scope-operations-2026-11-27.json).

All 151 sampled Robinhood screen updates matched values, identity and
timestamps. All three source cards were correct and fresh in those samples.
Robinhood provider-retrieval age had median 182 ms and p95 359 ms at the
sampled updates. The first matched screen event took 5.809 s from PP receipt
to verified archive ACK. Both baseline probabilities rendered at the same
font size for all 148 valid samples. The three unavailable samples showed
the reason.
[Browser summary](evidence/pp-robinhood-three-btc-summary-2026-11-27.json)
and [same event](evidence/pp-robinhood-same-event-report-2026-11-27.json).

The consolidated Grafana dashboard accepted and returned all six source-age
and PP-receipt-age series. [Readback](evidence/pp-robinhood-grafana-hosted-three-feeds-2026-11-27.json).
All 19 retained generations matched after the run. Collector and worker are
OFF, pending work is zero and temporary signing mounts/readers were erased.
[Preservation and cleanup](evidence/pp-robinhood-preservation-2026-11-27.json).
Robinhood median receipt interval was 1.000 s; provider retrieval to PP
receipt was 13.6 ms median and 122 ms p95. Those measurements describe
Robinhood system retrieval time, rather than an exchange-origin timestamp.
[Saved source timing](evidence/pp-robinhood-three-source-freshness-2026-11-27.json).
The application keeps one shared Robinhood REST poller with a one-second
cadence and rate-limit backoff. Reference history uses the existing guarded
writer and archive, with credentials mounted only on the collector backend.

Next work is the measured archive byte-packing experiment below. Coinbase
prewrite delivery is an optional measured latency follow-up. Changes to
deterministic input selection, permission for Robinhood retention/client
redistribution and the 72-hour rollout remain open. This short smoke proves
the new reference path and its saved values; it does not establish sustained
archive capacity for a longer workload.

## November 27, 2026 — Freshness and prediction-history acceptance measured

Release .4 completed the 9:00–9:15 p.m. Central BTC market 2980113 on the
4 GB Benchmark. The same first WebSocket quote reached FastAPI in 6.96 ms,
PostgreSQL commit in 21.82 ms, visible Chromium in 113–157 ms and verified
Supabase ACK in 887.86 ms. The independent hosted reader matched its payload.
[Same-event trace](evidence/pp-benchmark-freshness-same-event-2026-11-27.json).

All 860 observed Polymarket BTC-reference events matched the DOM. Median
source-bucket-start to PP receipt was 1.621 s, then receipt to browser was
0.188–0.231 s. The completed one-second bucket and REST delivery explain
much of this age. Coinbase's live estimate still hydrates through PostgreSQL.
Of 167 sampled ready Coinbase tick timestamps, 130 matched a unique local
outbox row. Median source to sampled SSE was 546 ms. The samples bound first
visibility from above. The database recorded outbox creation before commit.
[Feed and prediction methods](evidence/pp-benchmark-prediction-history-and-feed-split-2026-11-27.json).

The live prediction page displayed 86 forecasts in 467 ms. Requesting the
same page with archive verification took 1.881 s and reported pending ACKs.
All 86 matched after drain, as did all 170 forecasts for the full market. Actual hosted records tested
in a disposable local A/B assignment returned identical fields and order
across local, overlapping, mixed and hosted-only cases. The mixed case took
1.799 s and hosted-only 1.776 s. Retained PP A/B were preserved.
[Prediction matrix](evidence/pp-benchmark-prediction-history-and-feed-split-2026-11-27.json).

By the end of the post-stop drain, all 18,842 structured records had verified ACKs.
During the observed quarter, arrivals averaged 18.37 rows/s and verified ACKs
17.08 rows/s. Backlog peaked at 1,358 with sampled oldest age 74.26 s.
This run identifies a sustained archive capacity gap. In 739 of 763 batches,
adding the next ordered row would have exceeded the 256 KiB estimate. That row
may have arrived after batch selection. Median batch size was 19 and only one
reached the 50-row limit.
[Batch budget](evidence/pp-benchmark-page-budget-2026-11-27.json).
Across 20 uniformly sampled batches, actual canonical payload median was
120,788 bytes against median estimated admission of 255,078 bytes. Exact-byte
packing under the existing decoded ceiling is the next offline experiment.
[Actual encoded bytes](evidence/pp-benchmark-actual-page-bytes-2026-11-27.json).
[Live archive rates](evidence/pp-benchmark-freshness-archive-rates-2026-11-27.json).

The follow-up Robinhood release completed the acceptance above. It includes
one-second v1 price polling, a separate BTC/USD card, equal baseline UP/DOWN
prominence and per-poll price movement. The linked .6 readback verifies an
exact displayed event against PostgreSQL and Supabase. The US
market uses CF Benchmarks BRTI while the user's international comparison
uses Chainlink BTC/USD TWAP. Preserve those source distinctions.

### Local history admission regression

Three deterministic tests use real background threads with gated fixture
reads. An overlapping request to the same reader returns `history_busy`
for either entry point. Canceling the asynchronous caller holds the slot
until the underlying worker exits. Market and prediction readers can hold
their independent slots concurrently.

The related suite passed 73 tests with 16 external-fixture skips. In the
existing single-reader 500-row test, the local PostgreSQL 17 page took
25.3 ms and verified readback using in-memory archive objects took 24.2 ms.
These timings measure local fixture page reads. Hosted reader concurrency
under collection load remains unmeasured, and admission limits stay in place.

## November 27, 2026 — Add Robinhood BTC/USD to the Benchmark checkpoint

Complete the forecast, freshness and prediction-history acceptance below, then
qualify the Robinhood addition on a fresh Benchmark generation. Keep retained
A and B intact.

1. Collect the official Robinhood v1 BTC-USD quote once per second through one
   shared backend poller. Preserve its exact decimal price, spread fields,
   provider retrieval timestamp, PP receipt time and response provenance.
   Reuse the HTTP connection and sign each request. Respect rate-limit responses.
2. Show Coinbase BTC/USD, Polymarket BTC reference and Robinhood BTC/USD
   separately on Market, with source and age. Preserve the official Polymarket
   price to beat separately from these reference feeds.
3. Save Robinhood observations through the existing guarded PostgreSQL writer
   and archive outbox. Verify the same identities, payloads and hashes through
   the scoped Supabase reader while collection continues.
4. Verify the Robinhood midpoint's change from its previous valid poll and
   the equally prominent live baseline UP/DOWN probabilities. Measure actual
   polling cadence, display age, database commit, verified ACK,
   backlog and resource pressure. Verify prediction history across local A/B,
   overlap and archive-only reads using the accepted run's records.
5. Record observed results and remaining gaps here and in the milestone
   checklist before changing deterministic model inputs or advancing to 72 hours.

Live v1 authentication and BTC-USD response are verified on Benchmark.
Continuous persistence and three-source live acceptance remain pending.
The published Robinhood limit is 100 requests per minute per account, subject
to endpoint variation. A one-second poll uses 60 per minute before retries
and any other account consumers.
[Robinhood API documentation](https://docs.robinhood.com/crypto/trading/).

Robinhood's November 3, 2026 Crypto Customer Agreement section 15 restricts
storage, derivatives and redistribution of third-party information without
written consent. The permission applicable to long-term retention and a future
client-facing product remains an open deployment question.
[Crypto Customer Agreement](https://robinhood.com/us/en/crypto-customer-agreement/).

## November 27, 2026 — Forecast visibility, feed freshness and prediction history

Compare a new 15-minute market on the 4 GB Benchmark with the preceding run.
The three changes share an acceptance run and keep previous generations intact.

| Workstream | What the observer should see | Acceptance evidence |
| --- | --- | --- |
| Market dashboard | A live estimate or a specific abstention reason beside the last saved decision and its timestamp | Observe fresh, stale, market change and OFF states; distinguish unsupported ensemble and paid AI fields |
| Feed collection | Coinbase source and receive timestamps; separately published Polymarket BTC reference buckets | Compare ticker delay, persistence progress, reference update cadence, queue pressure and verified ACKs against the previous market |
| Saved prediction history | Market and time range, stable pages and coverage across local and hosted predictions | Compare ordered IDs, decision times, values and abstentions in A/B, overlap and archive-only cases; time the browser during collection |

Follow the [Benchmark dashboard](http://127.0.0.1:18433/dashboard) and
[TokenBot observability](https://heftychameleon632.grafana.net/d/jagbfc8/tokenbot-observability).
Polymarket supplies the contract price and official threshold. Coinbase is an
input to the existing baseline. Robinhood can provide a separately attributed
BTC/USD quote. The authenticated v1 GET on Benchmark returned a provider midpoint
and retrieval timestamp. The [one-second history and display path](../../backend/postgres/APPLICATION.md#robinhood-v1-btcusd-history)
passed a disposable PostgreSQL and Chromium test. The next qualified Benchmark
run must match a Robinhood browser event to its committed record and independently
read its hosted revision while all three BTC feeds collect. Adding this input
to a predictive model requires its own version and point-in-time replay.

## November 27, 2026 — Live display measured on Benchmark

The 4 GB Benchmark captured the complete 7:30–7:45 p.m. Central BTC market
2976913. Its first bid/ask was 0.6000/0.6100. Receipt was 30.735 s after
rollover. From receipt, FastAPI took 84 ms, the browser showed that event in
88–143 ms, PostgreSQL committed it in 290 ms, and verified archive ACK took
1.645 s. A separate hosted reader confirmed the exact payload. Database-refresh
polling missed that particular ID. [Same-event evidence](evidence/pp-live-same-quote-2026-11-27.json).

While collection ran, [500 local events](evidence/pp-live-market-history-2026-11-27.json)
reached the browser in 1.428 s and the [70-point Coinbase chart](evidence/pp-live-market-chart-2026-11-27.json)
in 261 ms. Hosted archive-only page timing remains a separate test. The writer
drained all 12,365 outbox rows. Source timestamp to application receipt for
the 4,208 target quotes was 18.211 s at median and 43.918 s at p95. The
writer queue repeatedly filled. Next, measure frame receipt independently of
writer admission and compare persistence service time under the same load.
Also trace the BTC reference display and legacy forecast fields to their actual
source timestamps, calculation workers and per-market inputs before extending
the run to 72 hours.

The calculation worker stored 168 target-market decisions and all 168 were
archived. Of these, 137 had numeric baseline probabilities, 29 abstained on
a stale Coinbase price and two on stale or missing candles. This run only
produced the Gaussian baseline. The legacy ensemble and AI fields need explicit
availability labels. On Market, distinguish a live estimate, its input age and
the last saved probability with its decision timestamp.

Coinbase delivered 4,256 ticks. Median source-to-read age was 13.463 s,
p95 46.752 s. The collector awaits each ticker write before its next read.
Compare the current path against local connection reuse with a fresh transaction
per tick and instrument receipt before the writer. The separate Polymarket BTC
index returned 898 positive-tick one-second buckets in 129 REST batches. The
median observed batch interval was 6.713 s. Test publishing the newest bucket
on receipt while retaining every bucket independently. Label source age and
receiver age separately. Grafana independently confirmed collector OFF and zero
pending after 12,365 verified ACKs. Mean incoming rate was 11.62 rows/s during
the sampled ON period. [Feed, forecast and archive measurements](evidence/pp-live-data-freshness-2026-11-27.json).

## November 27, 2026 — Live display and independent persistence

The combined application is deployed on the 4 GB Benchmark as
[v0.2.0-pp.benchmark.2](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.benchmark.2)
at commit `446d81d`. [Exact source CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46090369078),
[Benchmark CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46090897927) and
[Benchmark CD](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/46091017341)
passed. The generated-mode deployment kept collection and retention off. Chromium
observed Market for a complete refresh interval and then opened History, Models
and System. Each tab issued its own requests and the console reported no page
errors. [Deployed browser evidence](evidence/pp-benchmark-deployed-dashboard-2026-11-27.json).
After deployment the new origin `pp-live-pp-display-20261127-01` reached
READY_OFF. All 17 existing generation fingerprints matched, including the
24,044 raw records in retained trial05 A and 24,896 in trial06 B. The dashboard
reported healthy storage and a disabled collector. The next live window needs
the new origin's scoped Supabase writer and independent reader. Its first quote,
hosted receipt and 500-event History latency have yet to be measured.

Next Benchmark acceptance is one complete BTC 15-minute market on the direct
WebSocket writer. The [same-socket observer](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/225)
already measured discovery and first receipt. The default-off application
candidate sends validated quotes to the FastAPI RAM view and queues the same
event for PostgreSQL. Local PG17 and a delayed writer exercised receipt,
database commit, exact-value deduplication and structured archive ACK with
a test transport. Hosted readback and Benchmark browser latency are pending.

The [dashboard scheduling change](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/228),
[bounded history reader](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/229) and
[full-market Benchmark profile](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/230)
belong to this checkpoint. In Chromium against FastAPI and disposable PostgreSQL 17,
the same 500 ordered events reached the screen in 77–96 ms across four storage
states. The mixed page contained 250 verified fixture archive events and 250 local
events. [Browser measurements](evidence/pp-market-history-browser-2026-11-27.json).

For live acceptance, time the first quote and a current-generation History page
during collection. A new structured writer can prove that a quote reached
Supabase. Authenticating older sealed raw files uses a different reader scoped to
their historical origin. Record coverage, response bytes and browser time for each
tier actually read. Keep real hosted archive timing open until that reader is
available for the selected generation.

1. On a fresh Benchmark scope, measure REST discovery, subscription and first
   usable quote. Trace the same event ID through API publication, browser
   display, commit, database hydration and authenticated Supabase readback.
   Use the five-second receipt-to-API target. Preserve retained A and B.
2. Inventory legacy deterministic/dashboard inputs against captured, saved,
   archived and exposed fields. Document official values, computed values,
   delayed labels and unsupported inputs separately.
3. Verify a bounded dashboard history query across local A/B, overlapping
   archive copies and archive-only reads. Compare ordered IDs, exact values,
   count and latency while ingesting.
4. Replay one deterministic calculation at a pinned decision time across
   those same tiers. Compare its inputs, missing values and result. Keep the
   72-hour rollout deferred.

The dashboard work runs alongside the Benchmark profile preparation. Keep
Market on the RAM-backed event stream and run history, model and system
queries only for visible views. Measure the existing chart's SQL, fetched rows
and browser rendering before changing its indexes. History accepts a market,
time range, availability cutoff and stable cursor, with at most 500 rows per
page. Verify overlap removal, exact decimals and explicit gaps while the
collector continues. Preserve the local A/B and scoped archive data.

The first new source is Polymarket's published one-second BTC/USD reference
series. Save source and receipt timestamps and exclude zero-publication buckets
from fresh observations. Show Coinbase separately, keep its stale state visible,
and preserve its existing deterministic calculation inputs. The book quantity
at the best bid/offer is available from the captured order-book levels.
[WebSocket display](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/226) ·
[Reference inputs](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/227)

The last Benchmark smoke was local-only with a 540-second lease. A full
window needs a new controller-bound profile with independent structured drain.
Measure outbox growth and archive throughput before extending the collection
window. Raw local quotes stay generation-scoped. [Application and transport](../../backend/postgres/APPLICATION.md)

## November 25, 2026 CST — 4 GB PP rollover passed and WebSocket is next

The 4 GB PP Benchmark rollout qualified the Coinbase candle revision fix
for the observed rollover. Polymarket continued collecting through 10
rejected revisions, all five retained-generation fingerprints matched, and
the collector was off after the run. That closes the focused candle-fix
smoke described in the PP33 entry below. Broader I7 acceptance remains open.

On the same live BTC 15-minute market, WebSocket received the first usable
quote **9.746 s** after rollover, early REST **14.785 s**, and the canonical
REST collector **18.848 s**. The dashboard API showed the saved REST quote
**0.946 s** after receipt. WebSocket ran as an observer and still needs
its own receipt-to-dashboard measurement through the canonical writer.
The 4 GB host had at least **2,755 MiB** available with zero swap I/O or
OOM events. The run established headroom for that workload.
[Successful CD Benchmark](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45704911568) ·
[Sanitized Benchmark evidence](evidence/pp-benchmark-single-rollover-2026-11-25.json)

The 15-minute WebSocket client comparison is complete. The direct client
and official Python and JavaScript SDKs subscribed to the same BTC market
from one host. Across 2,747 matched updates, median delivery differed from
the direct client by less than 1 ms for each SDK. Keep the existing direct
Python client for the next PP smoke. Neither SDK showed a speed advantage
that warrants a collector change. [SDK benchmark results](../MILESTONES.md#november-25-2026-cst--websocket-client-comparison-complete)

On November 27, the read-only Benchmark observer proved a same-connection
subscription handoff. REST first found the next slug and its official price
to beat **13.450 s** after rollover. The already-open WebSocket delivered a
usable quote **23 ms** later. The matching REST book first delivered a
usable quote at **65.503 s** after 26 HTTP 404s. This supports keeping the
socket open across rollover and measuring discovery separately from quote
delivery. [Observer evidence](evidence/pp-benchmark-held-socket-rollover-2026-11-27.json)

1. **Add WebSocket as the primary live quote feed behind a default-off
   setting.** Subscribe to the upcoming market when its slug is available.
   Use REST market lookup for the slug, window, and official BTC price to
   beat. At rollover or reconnect, admit the first fresh, usable WebSocket
   or REST book quote for the same market through the single writer. Use
   WebSocket during healthy steady-state collection. Reject stale, duplicate
   and mismatched quotes, including late REST responses.
2. **Verify the canonical write and dashboard path on 4 GB PP.** Use the
   dedicated Benchmark CI and CD, preserve retained A and B, and measure
   subscription, first usable receipt, PostgreSQL commit, and API visibility.
   Keep the **5 s receipt-to-API target** and report pre-receipt wait
   separately. Check reconnect, quote deduplication, and Coinbase isolation.
3. **Keep the two BTC/USD inputs identifiable.** Track Polymarket reference
   price buckets separately from Coinbase spot and candles. Show source
   freshness and keep live contract quotes available when Coinbase is stale.

Keep the completed trial07 A → B → fresh A evidence. The 72-hour rollout
and dashboard redesign remain deferred during this milestone. The
verified 500-row history baseline remains the starting point for measuring
real deterministic dashboard reads against local PostgreSQL and structured
Supabase history.

[Detailed PP handoff](PP_WEBSOCKET_COLLECTOR_HANDOFF_2026-11-25.md) ·
[Session handoff](SESSION_HANDOFF.md) ·
[Milestone checklist](../MILESTONES.md)

## Supabase and PP performance baseline

November 25, 2026 CST, 5:43–5:46 p.m. The existing TokenBot observability
dashboard now includes Supabase disk read and write operations combined per
second, alongside hosted SQL, connections, scrape health, PP collector
status, archive lag and ACK panels. The disk panel uses five-minute rates
from the project's existing Prometheus source. It returned data after save
and reload. [TokenBot observability](https://heftychameleon632.grafana.net/d/jagbfc8/tokenbot-observability)

| Dashboard signal | Observed baseline |
| --- | --- |
| Supabase scrape health | 1 at 5:43 p.m. and at the prior four displayed minute marks |
| PgBouncer database connections | 1 at 5:43 p.m. |
| Hosted SQL statement rate | 0.00833 statements/s at 5:43 p.m. The execution-time panel also returned samples. |
| Hosted disk I/O | 2.56 completed operations/s at 5:46 p.m. |
| PP collector status, oldest pending record and verified ACK rate | Status Unknown. Archive lag and ACK panels had no samples in the last-hour view. Missing observations cannot establish zero backlog or a stopped collector. |

This is an idle hosted baseline. The last 4 GB feed comparison used a
local-only outbox, so it does not provide a concurrent hosted archive
throughput baseline. For the next archive workload, capture fresh PP
status, age of the oldest pending row and verified rows/s over the same
window as the hosted panels. Compare ACKs with actual incoming rows/s and
check whether backlog age grows or recovers.

### Performance work by database

- **PP VM PostgreSQL.** Keep the indexed archive cursor and paged
  fingerprint query. On the retained B read-only audit, the released path
  verified **56 pages and 50 objects in 195.076 s**. For the actual
  dashboard and deterministic queries, use the local PostgreSQL plan and
  write-to-API timings under concurrent ingestion. Measure buffer reads,
  sort work, locks and query latency before changing indexes. Supabase's
  hosted reports show its own workload.
- **Hosted archive.** Keep the pipelined read path and reuse scoped sessions
  with a fresh read-only transaction per verified page where that mode is
  qualified. The pinned 500-row read took **2.643 s cold** and **1.850–2.236 s
  warm**. Independent planning and execution totaled **11.101 ms** without
  returned rows. Profile connection setup, fetch/decode and integrity work
  on a slow hosted read before testing RPC or another index. Query Performance
  and connection metrics help distinguish SQL execution and pool contention
  from application-side time. [Supabase Reports](https://supabase.com/docs/guides/observability/reports)
- **Hosted Performance Advisor.** The live check returned four uncovered
  foreign keys in `history_v2`, eight unused-index notices and one Auth
  connection-strategy notice, all informational. Review foreign-key index
  candidates against actual history query plans and parent update/delete
  workloads. Review index use over a representative workload before removal.
  [Unindexed foreign keys](https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys) ·
  [Unused indexes](https://supabase.com/docs/guides/database/database-linter?lint=0005_unused_index)

### Benchmark monitoring and tuning order

Use **4 GB PP Benchmark** as the active preprod target. Treat 2 GB PP as
legacy and retain its archive and telemetry history. TokenBot Grafana's
collector status, A/B slot, quote count and age, oldest pending row,
pending rows and verified ACK rate now select `host="pp-benchmark"`.
The existing feed timings and host-resource panels already have recorded
Benchmark samples. The PP operational panels still need fresh samples.
Grafana rejected the historical collector and outbox import with HTTP 400.
A controlled write with the existing token and endpoint accepted a current
diagnostic sample (HTTP 204) and rejected the same sample format at the
rollover timestamp (HTTP 400). The endpoint returned an empty error body.
The test isolates timestamp age and confirms the write path accepts fresh
metrics. The Benchmark observer still needs to send operational samples
as it collects them. [Grafana timestamp rejection guidance](https://grafana.com/docs/mimir/latest/manage/mimir-runbooks/#err-mimir-too-far-in-past)

The archived local-only smoke recorded 5,356 pending rows
and ran with archive sync off, so it supplies no verified ACK throughput
baseline. Before evaluating archive load, connect the Benchmark observer
to the existing metrics destination and verify fresh status, slot and
outbox samples, then verify ACK rate during an archive workload.

1. **Collector and dashboard latency.** Use Polymarket WebSocket for
   primary live quotes, REST for metadata and recovery, and the VM-local
   PostgreSQL write and dashboard path. Measure boundary to first quote
   separately from receipt to commit and API exposure. Keep the 5-second
   receipt-to-API target.
2. **VM query load.** Profile the actual deterministic and history
   dashboard requests during collection. Use bounded time ranges and
   indexed cursor pagination, return only needed fields, and use the
   latest saved quote for live views. Use PostgreSQL plans and buffer
   counts to identify scans, sorts or lock waits before adding indexes.
   Track query p95, CPU, I/O wait, available memory and memory pressure.
   [Reading PostgreSQL plans](https://www.postgresql.org/docs/current/using-explain.html)
3. **Archive throughput.** Keep the indexed page reads and use scoped
   session reuse with bounded transactions where qualified. Compare
   incoming rows/s, verified ACKs/s, oldest pending age, retries and
   connection waits together. If sustained ACKs lag arrivals, time the
   write, verify and ACK phases before changing batch size. Keep row and
   byte caps and exact verification in the comparison.
   [Supabase connection options](https://supabase.com/docs/guides/database/connecting-to-postgres)
4. **Hosted SQL and capacity.** Start with the current structured-history
   reader and existing 500-row baseline. Test an RPC only if profiling
   finds sequential network trips that can be combined. Test a matching
   index if a real plan shows avoidable I/O or sort work. Use hosted
   connection waits, disk I/O and SQL time during the run to decide if
   capacity is the constraint.
   [Supabase query optimization](https://supabase.com/docs/guides/database/query-optimization)

## Plan map by workstream

- [December 15 lock fix, adoption and live archive headroom](BENCHMARK_LOCK_RECOVERY_2026_12_15.md).

- [Safe72-hour Benchmark archive/retirement implementation and remaining gates](BENCHMARK_72H_ARCHIVE_QUALIFICATION_2026_12_02.md).

- [Benchmark collection recovery and growth checks](#december-2-2026--collection-recovery-and-inventory-growth).
- [Measured Benchmark recovery policy and parallel acceptance plan](BENCHMARK_RECOVERY_QUALIFICATION_2026_12_02.md).

Each smaller plan has a direct link here. When adding a plan or handoff under
`docs/PLAN/`, add its link to the corresponding workstream and record any
change to the active checkpoint above.

### Project direction and original plans

- [Current direction](../CURRENT_DIRECTION.md) · [Strategic plan](../STRATEGIC_PLAN.md) · [Planning copy of the strategic plan](STRATEGIC_PLAN.md)
- [Original implementation plan](../BTC_Intelligence_Implementation_Plan.md) · [Original project summary](../BTC_Intelligence_Project_Summary.md) · [Original plan crosswalk](../PLAN_CROSSWALK.md)
- [Data access findings](../DATA_ACCESS_FINDINGS.md) · [Progress summary](../PROGRESS_SUMMARY.md) · [Session handoff](SESSION_HANDOFF.md) · [Milestone checklist](../MILESTONES.md)

### Live feeds, rollover and observability

- [Market layout, live estimate freshness and deployment safeguards](#december-2-2026--market-layout-and-collection-preserving-updates)

- [Capability-confined runtime updates — proposed qualification](CAPABILITY_CONFINED_RUNTIME_UPDATES.md)

- [Ownership timeout repair and sustained acceptance](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md)
  - [December 1 failure-path audit and offline regression tests](OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md#december-1--broader-failure-path-audit)

- [Quiet Polymarket quote recovery](../MILESTONES.md#november-27--recover-quiet-polymarket-quote-sessions)

- [PP WebSocket collector and archive handoff](PP_WEBSOCKET_COLLECTOR_HANDOFF_2026-11-25.md)
- [CP7 generated market-boundary smoke — November 17 CST](CP7_BOUNDARY_SMOKE_2026-11-17.md)
- [CP7 Coinbase reconnect candidate — November 17, 2026](CP7_COINBASE_RECONNECT_CANDIDATE_2026-11-17.md)
- [Coinbase source-age incident and opt-in diagnostics](PP_COINBASE_TIMING_DIAGNOSIS_2026-11-19.md)
- [Independent dashboard evidence audit](PP_DASHBOARD_EVIDENCE_2026-11-19.md)
- [PP saved forecast hydration consistency](PP_HYDRATION_CONSISTENCY_2026-11-19.md)
- [First PP live PostgreSQL trial — November 17 CST / November 18 UTC](PP_LIVE_FIRST_TRIAL_2026-11-17.md)
- [PP live diagnostic trial — November 17 CST / November 18 UTC](PP_LIVE_DIAGNOSTIC_TRIAL_2026-11-17.md)
- [PP18 combined observation and retained-A outcome](PP18_COMBINED_OBSERVATION_2026-11-19.md)
- [PP23 reconnect repair and failed initial-A recovery](PP23_RECONNECT_AND_FAILED_A_RECOVERY_2026-11-20.md)

### PP release, CI, CD and trial admission

- [Local environment copy ignore checks](../MILESTONES.md#november-27--ignore-local-environment-file-copies)

- [Independent pipeline checkpoint — November 12, 2026](INDEPENDENT_PIPELINES_2026-11-12.md)
- [Preprod merge CI smoke failure — November 15, 2026](PP_CI_BOUNDARY_FAILURE_2026-11-15.md)
- [PP21 fenced forward bootstrap](PP21_FENCED_FORWARD_BOOTSTRAP_2026-11-19.md)
- [PP23 deployment and OFF readiness — November 20, 2026 UTC](PP23_DEPLOYMENT_READY_OFF_2026-11-20.md)
- [Exact second-trial cloud scope](PP23_SECOND_TRIAL_CLOUD_SCOPE_2026-11-19.md)
- [Exact third PP trial scope — offline candidate](PP_THIRD_TRIAL_SCOPE_2026-11-20.md)
- [PP generated-profile leave readiness review — November 17, 2026 CST](PP_LEAVE_READINESS_REVIEW_2026-11-17.md)
- [Durable generated smoke capacity](PP_GENERATED_STORAGE_CAPACITY_2026-11-19.md)
- [Exact local PP trial-origin source slice](PP_EXACT_TRIAL_ORIGIN_SOURCE_2026-11-19.md)
- [Offline PP A → B → fresh A admission evidence](PP_REHEARSAL_ADMISSION_2026-11-19.md)
- [Exact trial host preparation, source only](PP_TRIAL_HOST_PREPARATION_2026-11-19.md)
- [Exact trial cloud child profiles and readiness](PP_TRIAL_CLOUD_HOST_2026-11-19.md)
- [Exact fresh PP trial cloud scope — source-only review](PP_TRIAL_CLOUD_ORIGIN_2026-11-19.md)
- [Exact trial cloud application wiring — source only](PP_TRIAL_CLOUD_RUNTIME_2026-11-19.md)
- [Exact trial archived-history reader attestation — source only](PP_TRIAL_READER_ATTESTATION_2026-11-19.md)
- [PP cloud binding preflight — November 17, 2026](PP_CLOUD_BINDING_PREFLIGHT_2026-11-17.md)

### Rolling windows, archive and retirement

- [Long-window checkpoint and local data retention qualification](LONG_WINDOW_QUALIFICATION.md)
- [Local connection admission, reader isolation and safe adoption](LOCAL_DATABASE_CONNECTION_BUDGET.md)
- [Future collection-preserving collector upgrade protocol](CONTINUOUS_COLLECTOR_HANDOFF.md)

- [PP archive and retirement flow — November 17, 2026](CP6_PP_ARCHIVE_FLOW_REVIEW_2026-11-17.md)
- [CP6 active structured sync preparation — November 17 CST / November 18 UTC](CP6_ACTIVE_STRUCTURED_SYNC_PREPARATION_2026-11-17.md)
- [CP6 bounded structured drain: first offline slice](CP6_BOUNDED_STRUCTURED_DRAIN_REVIEW_2026-11-18.md)
- [CP6 PP structured one-shot mount review — 2026-11-18](CP6_PP_STRUCTURED_ONE_SHOT_MOUNT_REVIEW_2026-11-18.md)
- [CP6 sealed structured drainage — November 17 CST / November 18 UTC](CP6_STRUCTURED_DRAIN_2026-11-17.md)
- [CP6 structured import preparation — November 17, 2026](CP6_STRUCTURED_IMPORT_PREPARATION_2026-11-17.md)
- [CP6 PP raw archive host control — review](CP6_PP_RAW_ARCHIVE_HOST_REVIEW_2026-11-18.md)
- [CP6 PP raw archive one-shot entry point — review](CP6_PP_RAW_ARCHIVE_ONE_SHOT_REVIEW_2026-11-18.md)
- [Historic PP B seal and bounded archive candidate](PP_HISTORICAL_DRAIN_SOURCE_2026-11-19.md)
- [Source qualification: continuous PP A → B → fresh A](PP_SEAMLESS_CYCLE_SOURCE_2026-11-19.md)
- [PP retirement phase accounting and opt-in session reuse](PP_RETIREMENT_PHASE_REUSE_2026-11-19.md)
- [Verify a separate copy of one PP raw archive](PP_RAW_RECOVERY_DRILL_2026-11-19.md)
- [Finite read-only retained A audit candidate](PP_RETAINED_ARCHIVE_AUDIT_2026-11-19.md)
- [PP21 complete retained-A read-only verification](PP21_CANONICAL_RETAINED_AUDIT_2026-11-19.md)

### History reads, query performance and research

- [Cold readback performance: binary result-format investigation](COLD_READBACK_PERFORMANCE_2026-11-19.md)
- [Structured cold-history source and API composition candidate](COLD_STRUCTURED_HISTORY_CANDIDATE_2026-11-19.md)
- [Hosted history integration research and offline prototype](HOSTED_HISTORY_INTEGRATION_2026-11-19.md)
- [Source-only PP HTTP history capture](PP_HTTP_HISTORY_CAPTURE_2026-11-19.md)
- [PP local archive page lookup study](PP_LOCAL_RETENTION_QUERY_STUDY_2026-11-19.md)
- [Point-in-time research parity prototype](PP_POINT_IN_TIME_RESEARCH_PROTOTYPE_2026-11-19.md)
- [PP readback: measured recommendation and bounded next probe](PP_READBACK_BENCHMARK_HANDOFF_2026-11-19.md)
- [Structured exact readback: reuse already verified canonical bytes](PP_READBACK_CANONICAL_BYTE_REUSE_2026-11-19.md)
- [PP latest receipt lookup: guarded source candidate](PP_RECEIPT_LATEST_INDEX_2026-11-19.md)
- [Two-generation history evidence — source qualification only](PP_TWO_GENERATION_HISTORY_EVIDENCE_2026-11-19.md)

### Supabase dashboard, capability tests and access

- [Supabase browser capability review — November 19, 2026](SUPABASE_BROWSER_CAPABILITIES_2026-11-19.md)
- [Supabase deep navigation and integration review](SUPABASE_DEEP_NAVIGATION_2026-11-19.md)
- [Supabase integrations for PP and production history](SUPABASE_INTEGRATION_MATRIX_2026-11-19.md)
- [Supabase capability tests for PP and research](SUPABASE_ISOLATED_CAPABILITY_LAB_2026-11-19.md)
- [Supabase followups after the deep dashboard review](SUPABASE_NEXT_STEPS_2026-11-19.md)
- [Hosted Supabase investigation](HOSTED_SUPABASE_INVESTIGATION_2026-11-19.md)
- [CP6 Supabase contract review — November 15, 2026](CP6_SUPABASE_CONTRACT_REVIEW_2026-11-15.md)
- [CP6 PP private-history SQL role review — November 17, 2026](CP6_PP_HISTORY_ROLE_REVIEW_2026-11-17.md)
- [CP6 PP Storage permission review — November 17, 2026](CP6_PP_STORAGE_POLICY_REVIEW_2026-11-17.md)
- [CP6 PP Storage Auth delivery — review, not executed](CP6_PP_STORAGE_AUTH_INSTALL_REVIEW_2026-11-18.md)
- [PP market-raw Storage binding and qualification](PP_STORAGE_BINDING_REVIEW_2026-11-17.md)
- [PP Storage authenticated-readback operation amendment](PP_STORAGE_LEGACY_READBACK_REVIEW_2026-11-17.md)

### Deployment references and evidence

- [Runtime review](../../deploy/preprod/RUNTIME_REVIEW.md) · [Controller transfer](../../deploy/preprod/CONTROLLER_TRANSFER_REVIEW.md) · [Live observation](../../deploy/preprod/LIVE_OBSERVATION.md) · [Archive identity provisioning](../../deploy/preprod/PP_ARCHIVE_IDENTITY_PROVISION.md)
- [CI PP Benchmark](../../.github/workflows/ci-pp-benchmark.yml) · [CD Benchmark](../../.github/workflows/cd-pp-benchmark.yml)
- [Evidence directory](evidence/) · [Schema qualification](evidence/cp2-schema-local-2026-11-12.md) · [PostgreSQL lifecycle proof](evidence/pg-lifecycle-2026-11-12.md) · [Retained-B transaction diagnostic](evidence/pp30-retained-b-local-transaction-hold-2026-11-23.md)

## November 24, 2026 CST — PP33 first-quote comparison incomplete

PP33 (`b7826e8`) observed four matching BTC 15-minute markets.
The canonical REST collector was the sole writer. The early REST and
authenticated Polymarket US WebSocket readers were observational.
Times are seconds after market rollover.

| Boundary (CST) | Early REST quote | WS quote | Canonical receipt | Dashboard API |
| --- | ---: | ---: | ---: | ---: |
| 2:00 p.m. | 21.990 | 22.435 | 31.667 | 32.839 |
| 2:15 p.m. | 66.462 | 10.968 | — | — |
| 2:30 p.m. | 123.919 | 19.942 | — | — |
| 2:45 p.m. | 64.432 | 8.865 | — | — |

The first boundary was the only complete matched trace. Canonical receipt
to durable commit took 114 ms and receipt to API visibility took 1.172s.
At 2:30 p.m., an authenticated WS book with an in-window exchange timestamp
arrived 104 seconds sooner than the REST quote. That comparison held the
market, host and clock constant while the collector was OFF.

The collector stopped during the second boundary at 2:15:40 p.m. CST
with `coinbase_candle_write.invalid_or_unavailable`. A subsequent read
of the same candle range found changed OHLC values for 11 already
accepted Coinbase minute buckets. The exact failing response was
unavailable. PR #216 preserves the first committed candle, reports the
rejected revision and lets Polymarket continue. Other identity errors,
durable storage holds and lease failures remain fatal. Isolated PostgreSQL 17
and exact merged preprod CI passed. The fix awaits PP deployment and live
qualification.

During live collection, the 2 GB VM had at least 852 MiB available, zero
swap activity and zero OOM kills. It recorded 49.7 ms of cumulative full
memory pressure. The sampled structured queue peaked at 38, then reached
zero with 14,205 verified acknowledgements. Both collectors and the scoped
worker are confirmed OFF. Five retained-generation fingerprints matched.
The observer and its temporary credential mounts were removed.

Keep the previous PP32 A → B → fresh A acceptance evidence. The November 25
decision accepts the existing PP33 REST/WebSocket observations for the
transport comparison and removes the repeat four-boundary requirement.
I7 remains open. The pending test for the merged candle fix is a focused
PP smoke across one market boundary. Confirm Polymarket writes advance
and the dashboard shows the new market and a fresh quote. Use the existing
injected-conflict regression to prove continuity during the exact candle
revision failure. An ordinary live rollover does not establish broader
Coinbase fault isolation. Production and retirement remain held.

[PP33 evidence](evidence/pp33-polymarket-boundaries-2026-11-24.json) ·
[Exact deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45472981873) ·
[Exact candle-fix CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45481679690)

## November 24, 2026 CST — Quiet retained-B history passed before the PP33 comparison.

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

[Quiet profile and previous dashboard observations](evidence/pp32-retained-b-500-quote-diagnostics-2026-11-24.json).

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

[Trial07 evidence](evidence/pp32-trial07-admission-2026-11-24.json).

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
[Indexed audit evidence](evidence/pp31-indexed-trial06-b-read-only-2026-11-24.json).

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
[Rollout evidence](evidence/pp31-trial07-deployment-headroom-hold-2026-11-24.json).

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
[Read-only evidence](evidence/pp30-trial06-b-optimized-read-only.json).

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

## November 23, 2026 CST — Trial07 size-triggered rehearsal preparation

Generated PostgreSQL 17 passed the two sized switches and both verified
physical removals at source `09ea236`. All 15 focused tests and
[exact Linux CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/45302294890)
passed. The rehearsal uses **32 MiB** as its candidate trigger. Record actual
sealed allocation, overshoot, raw objects and structured page and byte counts
on each leg. A raw partition's size alone does not bound structured readback.

Require the exact trial07 origin, release and profile in preparation, operator
admission, controller authorization and retirement. Before each permit, the
authorized PP operator records a separate freeze of at most 295 seconds,
covering all administrators and privileged automation that can change that
seal's Storage objects, structured history or access policy. Normal successor
writes may continue. Trial06 authority cannot authorize trial07 removal.
The user confirmed both future announced trial07 windows in item
`01a20b1f-cafa-74b3-8f6c-3bfbb3692fff`. Each window still needs its own start
and expiry recorded against the exact seal before permit issue.
Fresh readback still has 240 seconds, and local retirement must finish within
30 minutes of the original seal. A verification or permit failure preserves
the partition.

After both verified retirements, durably stop PP, drain structured writes,
seal the terminal fresh A, verify its archive independently, and prove its
history is queryable while preserving its local partition. Preserve trial05,
trial06 B and the attached trial06 terminal A. Production remains OFF.
Trial07 has not started live.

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
diagnostic. [Diagnostic evidence](evidence/pp30-retained-b-local-transaction-hold-2026-11-23.md).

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
[Isolated qualification](evidence/pp30-retained-b-statement-diagnostic-isolated.json).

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

[Full trial06 outcome](evidence/pp30-trial06-live-result-2026-11-23.json).

A separate read-only retained B first-page diagnostic stopped in local
reconstruction with PostgreSQL `QueryCanceled` after 3.577 seconds.
The attempt made zero hosted page requests. It did not isolate the local
statement or establish an exact-revision timing for Supabase. The next
diagnostic should time the local guards and page query separately before
attributing this hold to hosted SQL. B remained intact.
[Diagnostic evidence](evidence/pp30-trial06-retained-b-first-page-hold-2026-11-23.json).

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

[First retirement evidence](evidence/pp30-trial06-a-retired-2026-11-23.json).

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

[PP30 readiness evidence](evidence/pp30-trial06-ready-off-2026-11-23.json).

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
release. [Qualification evidence](evidence/pp30-trial06-cloud-and-controller-2026-11-23.json).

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

[Full readback evidence](evidence/pp29-trial05-retained-a-reuse-2026-11-23.json).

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

[Sanitized outcome and phase timings](evidence/pp29-trial05-retirement-hold-2026-11-23.json).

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

[Sanitized readiness evidence](evidence/pp29-trial05-ready-off-2026-11-23.json).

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

[Sanitized deployment and preservation evidence](evidence/pp28-deployment-2026-11-23.json).

## November 23, 2026 CST — PP27 trial04 stopped before A could seal

**Trial04 FAILED before storage rotation.** PP27 source `17ba31e` admitted
the one-use collector at 11:59:09.700 a.m. CST. Its durable writer went OFF
at 12:00:03.798 p.m. CST after 54.098 seconds. The private operator reported
`ownership.lease_lost`. In PP27 this code covers a negative ownership result,
a watchdog deadline and an exception in either of two database reads.
The underlying trigger remains unproven. The Polymarket quote received after
noon carries a pre-boundary source time. New-market quote acceptance remains open.

Initial A remains attached with 659 raw events, including eight Polymarket
quotes. Its 705 structured outbox records were acknowledged and zero remain
pending. Raw archival requires a seal, which this attempt never reached.
Both prior trial03 partitions remain attached and verified. Neither trial04
freeze window opened, no B was created, and zero partitions were removed.

PP collection and both trial cloud workers are confirmed OFF. The original
production service setting was restored after durable PP OFF. Production is
still held by its existing legacy storage guard.

The successor on review uses one exact session-ID, enable flag and expiry
read for the watchdog. It preserves the two-second watchdog deadline,
transactional write fences and OFF-on-failure behavior. Sanitized operator logs
distinguish a negative ownership result from a watchdog timeout or database
failure. The successor requires exact CI and a fresh, separately scoped PP
trial. A consumed trial04 admission and its nonempty initial A remain evidence.

[Sanitized trial04 evidence](evidence/pp27-trial04-boundary-stop-2026-11-23.json).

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

[Sanitized PP27 deployment and ready-OFF evidence](evidence/pp27-trial04-ready-off-2026-11-20.json).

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

[Retained B readback and host preservation](evidence/pp26-retained-b-independent-readback-2026-11-20.json).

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

[Sanitized timing and query-wait evidence](evidence/pp26-retained-a-diagnostic-2026-11-20.json).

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

[Sanitized recovery evidence](evidence/pp26-retained-b-archive-2026-11-20.json)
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

[Sanitized outcome and recovery evidence](evidence/pp26-live-retirement-hold-2026-11-20.json).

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

[Sanitized admission/observation evidence](evidence/pp26-live-admission-2026-11-20.json).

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
remain unproven. [Sanitized deployment/rebind evidence](evidence/pp26-deployment-rebind-2026-11-20.json).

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

[Recovery evidence](evidence/pp25-quiescent-recovery-2026-11-20.json).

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

[Exact deployment and hold evidence](evidence/pp25-deployment-entry-hold-2026-11-20.json).

## November 19, 2026, evening CST — PP25 controller identity qualified

Controller `16f7e3ec…` was installed from exact-CI-qualified `bd842fc` without
creating authority or changing PostgreSQL. Dedicated identity workflow
44666918397 passed at `6f53f5d`; this profile binds its observed result.
Trial03 host credentials were confirmed absent by a metadata-only check and
then staged create-only (10 files), without starting collection or cloud writes.
Existing trial03 Supabase qualification remains attributed to source `413aac3`;
no roles or objects were recreated. PP25 application publication/deployment and
live A → B → fresh A acceptance remain next. Production is unchanged.

[Observed identity](evidence/pp-controller-identity-2026-11-20-16f7e3ec.json).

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

[Preserved restoration/cache evidence](evidence/pp24-restoration-hold-2026-11-20.json).

## November 20 UTC — PP24 deployment held; startup and candle fixes tested

Exact merge source `d5615a3` passed CI44663447570 and publication44664123475
(v0.2.0-pp.24). CD44664385511 failed at smoke with
`host_operator_loopback_unavailable`; recovery stopped the candidate and
preserved PostgreSQL. No live collector started. PostgreSQL remained healthy
and was not recreated. The API returned /state/current at02:59:10.542UTC;
operator startup completed at02:59:10.868UTC, then recovery stopped it. No
operator HTTP requests were logged. This supports a startup-readiness race.

Smoke previously checked operator loopback once, although Compose health only
proved the API. The candidate reuses the existing bounded generated-host
readiness poll for smoke and restore; only connection/timeout startup errors
retry. Malformed/token/auth/state failures remain immediate holds.

Legacy comparison also found candle-request failures could still terminate PP's
whole supervisor. The candidate degrades only exact candle fetch timeout,
transport,429 and5xx codes at the unchanged60–300-second cadence; Polymarket
continues, with payload-free failure/recovery logs. Write/auth/schema and
ownership failures remain fatal; missing reference data never becomes fresh.

Local controls271 tests passed(14 platform skips); candle6, supervisor9 and
Coinbase26 tests passed. Independent local review reran46 controller and6 candle
tests successfully. Exact candidate CI/release and forward PP restoration remain
next. Actual trial03 cloud allow/deny/readback and old-scope preservation passed;
no new live trial or deletion occurred. Phase1.75/I7 remain OPEN.

[Deployment failure evidence](evidence/pp24-operator-readiness-failure-2026-11-20.json).

## November 20 UTC — fresh trial code and controller qualified

PR #194 merged as `66178cf`. Exact source `413aac3` passed push CI
44661102402 and PR CI44661109552; the earlier external-fixture PATH failure is
preserved, corrected and independently reproduced/passed in external DSN mode.
The old PP23 profile was restored with collection OFF by stopping only four
application services before the original leave checks. PostgreSQL was untouched;
no cache purge or memory-guard change. The current headroom hold was process
memory, not disk capacity (about56GB free).

The successor controller `ec2e8baf…` is installed from qualified `413aac3` and
passed dedicated deployment-identity run44662010928. This profile binds that
observed result; it is not application deployment or collector ON. Fresh trial03
cloud enrollment and its allow/deny/readback qualification are in progress.
Both30-minute live rotations, concurrent archive/deletion and dashboard/history
acceptance remain OPEN. Production remains unchanged by this release.

[Identity evidence](evidence/pp-controller-identity-2026-11-20-ec2e8baf.json).
[Old profile recovery](evidence/pp23-profile-recovery-2026-11-20.json).

## November 20 UTC — failed A recovered; fresh Polymarket-priority trial preparing

The previous live trial remains **FAIL before A → B**. Its retained initial A
has now been sealed with collection OFF, archived and independently verified:
**18,930 raw records in 38 objects, 20,362 structured records, zero pending**.
Independent readback used 81 requests / 35,230,341 bytes within the 240-second
budget. Source and older metadata fingerprints were preserved. **No partition
was deleted.** Production's previous setting and the temporary fwupd pause were
restored. Archive worker stopped after verification.

PR #193 merged as `6a09ed4`: transient Coinbase transport failures now reconnect
within the finite lease instead of exhausting a lifetime retry cap and ending
Polymarket collection. The concurrent regression proves Polymarket writes and
rotation continue while Coinbase retries; stale-reference forecasts abstain.
This is tested code, not a completed live rotation result.

The fresh trial03 candidate retains failed trial02 intact, requires its exact
verified archive and independent audit, and uses separate origin/credentials.
Local qualification: **580 backend tests (66 platform skips), 265 controls
(14 platform skips), 11 CI-control tests passed**. Exact successor Linux CI,
controller/release qualification and live A → B → fresh A remain pending.
A host leave attempt returned `entrypoint_precondition_failed`; read-only
inspection shows state `leaving`, collector OFF and 1,042,944,000 available
memory bytes. Recovery cause is being checked; do not repeat admission or
install a successor controller over unresolved old-profile state.

Next: recover the old profile, qualify/deploy the successor, then run two full
30-minute windows. Each sealed partition needs independent authenticated
readback before deletion while its successor keeps collecting. Both retirements,
archived history and dashboard freshness still require live evidence.
Phase 1.75/I7 remain OPEN.

[Failed-A archive evidence](evidence/pp23-failed-a-archive-2026-11-20.json).
[Fresh trial scope](PP_THIRD_TRIAL_SCOPE_2026-11-20.md).

## November 19 CST — PP23 live attempt stopped before first rotation

**FAIL, not a completed A/B trial.** Deployed `f964c93` started the exact trial02
collector at approximately 7:14 p.m. CST. The operator recorded
`coinbase_stream.ws_closed_error` and durable OFF at **7:38:52 p.m. CST**
(`2026-11-20T01:38:52.370522Z`), before the scheduled 7:45 first seal.
Initial A remains attached and unsealed: **18,930 raw rows, 20,362 structured
ACKs, zero pending**, zero raw manifests. No B, fresh A or deletion was observed.

The 7:30 market boundary recovered without ending collection. Observed API/SSE
and dashboard/history requests stayed below two seconds. Freshness failed:
Coinbase exceeded 30 seconds in 90 ON samples, maximum 70.589 seconds. An
87.596-second observer gap is preserved; it is not evidence of a collector stop.
The code has rolling and lifetime reconnect limits, but the stop code does not
identify which limit fired or distinguish upstream from local receive backlog.
Do not label a raised reconnect limit a demonstrated freshness fix.

PP durable OFF was independently confirmed, both cloud workers stopped, the
production API's original storage-held collector setting restored, and the
reviewed temporary fwupd pause restored without persistent enablement changes.
All collected data remains local. The next work is tested reconnect diagnostics
and resilient transport recovery, followed by a narrowly scoped OFF-only archive
of this failed initial A; do not misuse the final-three-generation drain helper.
A new qualified attempt must still prove both retirements and historical reads.
Phase 1.75/I7 remain OPEN.

[Sanitized run and recovery evidence](evidence/pp23-live-stop-2026-11-20.json).
[Reconnect and failed-A recovery candidate](PP23_RECONNECT_AND_FAILED_A_RECOVERY_2026-11-20.md).

## November 20 UTC — PP23 deployed; fresh trial OFF readiness passed

PR #192 source `f964c93` passed exact merge CI 44647163600, publication
44647852318 and CD 44648041989. All generated deployment checks, including
recovery, passed. Exact trial02 initial A `41c82044-0fb8-4900-bea0-7c43ba079ff0`
reached `PP_LIVE_READY_OFF`; both source-bound cloud workers started with
collection OFF. This snapshot contains no ON receipt or live acceptance PASS.

Instrumented entry exposed the unchanged 1 GiB guard: 1,071,587,328 available
bytes versus 1,073,741,824 required. A reviewed, reversible idle `fwupd` pause
provided headroom without changing the guard. Its 120-minute automatic restore
is armed; explicit restoration and observed restoration completion remain pending.
Production's API collector is temporarily OFF/process-fenced, with no production
database change; restore its prior configuration after PP final drain/readback.
The authorized two-leg observation, concurrent archive/deletion proof and final
cleanup remain open. Phase 1.75/I7 remain OPEN.

[Deployment, holds and maintenance](PP23_DEPLOYMENT_READY_OFF_2026-11-20.md) ·
[Sanitized evidence](evidence/pp23-deployment-readiness-2026-11-20.json).

## PP23 terminal drain qualification

The default-off `pp_final_trial_drain` helper seals only the final stopped A
of the exact trial 02, after both earlier generations have genuine, timely
retirement evidence and their physical partitions are absent. It checks exact
counts, acknowledged outbox, writer epoch and original admission. It creates
no fourth generation and authorizes no deletion of final A. Five real PG17
cases passed with owned and restricted-role harnesses, plus an independent
five-test review. Existing CI discovers the new PostgreSQL test module.
Final A remains retained after archival and independent readback.

## November 19 — PP23 release preparation, live proof still pending

Exact application source `59c5993` passed Linux CI 44643071297; combined
source `1f5f15e` passed push CI 44644055724 and PR CI 44644062715.
PR #191 had already merged the prior drain evidence; successor PR #192 carries
the fresh trial changes. The old01 trial left cleanly after the unchanged
1 GiB host-memory guard identified insufficient headroom. Only idle calculation
and lifecycle containers were temporarily stopped; the normal leave restored
all generated services. PostgreSQL and API stayed available, collector OFF.

Installed controller `65de5662…` through the pinned code-only transfer.
Independent02 cloud identities passed actual synthetic create/readback and
cross-origin denial checks. Existing policy/role/grant hashes and legacy/01
receipt/revision counts are unchanged. Ten new02 credentials were staged without
replacing old paths. No new live collection or local retirement has occurred.
The next gates are verified controller profile, exact release publication/CD,
then the authorized two-leg live trial. Production is unchanged.

[Preparation evidence](evidence/pp23-release-preparation-2026-11-19.json).

## November 19 — retained PP22 drain and archive PASS

Completed before any new live rotation, with PP collection durably OFF.
Exact drain source `a9e51dd` passed CI 44635662957; maintenance source
`3850776` passed CI 44636450530. All **4,888 pending structured records**
were written, freshly read back and acknowledged in **126.359 seconds**
(**38.683 records/s**, above the unchanged 13.6/s prerequisite). The 98 pages
used at most 50 records; no failures, retries or timeouts occurred. Final
structured count is 5,651 acknowledged, zero pending.

Sealed initial A without a successor, then archived all **5,241 raw rows in
11 objects**, in 18.243 seconds of archive-worker elapsed time. Independent
read-only credentials verified every object and all 5,651 structured rows:
25 requests, 9,838,974 bytes, within the 240-second audit budget. Raw remains
attached, with the same seal digest. **No local deletion was authorized or
performed.** Prior PP21 A/B archives remain preserved.

This passes the user's drain/archive prerequisite, not the failed original
live trial or concurrent throughput acceptance. No new live run started.
The deployed application remains pp.22. Runtime wiring of the measured
connection-reuse/sync-barrier path and Coinbase gap hydration is under review.
The old one-use origin cannot be reset: a new qualified admission must preserve
its sealed data before another A → B → fresh A rehearsal. Production,
retirement and paid AI settings are unchanged. Phase 1.75/I7 remain OPEN.

[Sanitized full drain/archive/readback evidence](evidence/pp22-retained-drain-archive-2026-11-19.json).

## Next authorized PP live rehearsal — fresh trial 02

The user authorized deploying the fixes and continuing through A → B → fresh A,
with each outgoing generation archived and removed within 30 minutes while the
successor collects and the dashboard remains usable. The completed trial 01
archive stays attached and unchanged; it is not reset into an empty trial.

Parallel implementation prepares one explicit new origin,
`pp-live-pp-trial-20261119-02`, with independent restricted SQL/Auth identities
and source-bound host proofs. An additive local migration extends the same
capture and retirement checks; unknown origins remain rejected. The release
includes the measured revision-selection fix, trial-only connection reuse and
synchronized batching, plus Coinbase price hydration during market-discovery
gaps. Discovery gaps must remain truthful and cannot fabricate forecasts.

Execution order: exact-source tests/CI → additive cloud isolation/readback proof
→ reviewed controller and PP release → OFF admission and cloud-worker readiness
→ temporary production collector fence → actual live observation. Each outgoing
generation spans two official 15-minute markets. Record actual ON and switch
receipts, intake/ACK/backlog, API/SSE and forecast ages, archive and retirement
results, and post-retirement history. Final readback and exact deletion retain
the existing bounded administrator-change freeze and reader/reference gates.
After the test, durably stop PP and drain its last retained generation before
restoring the previous production collector configuration. No production data
migration, paid AI or trading is included. A failed run remains failed even if
its data is subsequently archived successfully.

The offline 38.683/s result is not a live-throughput claim. Runtime qualification
must show collection continuing while archival catches up; save/heartbeat must
stay below one second, API requests below two seconds and feature/input ages
within 30 seconds when the required market inputs are available. Source outages
and missing inputs remain explicit and are recorded separately from performance;
truthful abstention does not by itself satisfy the freshness acceptance target.
[Second-trial cloud scope](PP23_SECOND_TRIAL_CLOUD_SCOPE_2026-11-19.md).

## Active master plan — PP rotation, usable history, and archive performance

November 19, 2026. Scope is read-only collection and deterministic analysis for
Polymarket US BTC 15-minute markets. Release operations and application
research run in parallel. Keep the live calculation on the VM, with one
collector and visible freshness and coverage. Keep production and PP origins
separate. One-hour collection, trading and paid AI remain deferred.

Prepare the deterministic history probe from step 4 before either retirement
in step 3. Save its exact input IDs, values and recalculated output against
retained data, then repeat the same query after each partition drop.

| Step | Work and current evidence | Acceptance |
| --- | --- | --- |
| 1. Restore PP release and preserve both generations | PP20 stopped at a generated smoke-queue cap. [#177](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/177) merged the generated-storage fix. [#181](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/181) merged the fenced PP21 forward recovery source. PP21 host recovery, [normal deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44562705669) and the independent retention snapshot passed. A and B still hold 28,411 and 9,784 raw rows. All 42,133 live acknowledgements matched, pending records and outcome counts remained zero, and collection stayed off. | The release operator proves the intended image and schema, preserves A/B identities and counts, and passes smoke and normal deployment acceptance. |
| 2. Finish exact readback and measure the bottlenecks | The indexed PP20 audit held after 62 of 63 structured pages ([#178](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/178)). A read-only PP21 diagnostic using exact qualified [#180](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/180) transport bytes now passed all 57 raw objects / 28,411 rows and all 63 structured pages / 31,162 rows: core 214.390169 s of 240 s, with 25.609910 s remaining; attached-container interval 219.458 s. The scoped first 500-row read passed in 2.163305 s, and retained before/after fingerprints matched. This is diagnostic readback qualification, not a normal deployment, live-continuity trial or retirement authorization. [Exact evidence and limits](PP21_CANONICAL_RETAINED_AUDIT_2026-11-19.md). | Same first page remains under four seconds. Full protected, receipt, revision, projection and raw-object verification passes all scoped pages within 240 seconds with measured margin and the existing request/byte budgets. Record restricted-reader proof. A read-only replay cannot authorize DROP or qualify collection continuity. |
| 3. Prove a full A → B → fresh A trial | PP18 observed the first switch and archived A's 28,411 raw rows, but B stopped after 20m32s and A remained attached. Obtain fresh release-owned authority for another trial. | Collect two full 15-minute markets in each outgoing generation. While the successor keeps writing, verify and retire the exact outgoing partition within the existing 30-minute seal window. Repeat for B with a fresh A generation. Bind each run to a fresh seal and its permit. Verify continued successor writes, forecast freshness or explicit abstention, and retrieval of both retired UUIDs. Keep shared core history and deduplication intact. |
| 4. Make history usable by deterministic calculations across rotation | The offline `88c59ac` prototype composes one reviewed market/generation before and after a generated partition drop. It returns saved snapshots and predictions and separate labels in the generated case. [#185](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/185) corrects the protected outcome wrapper to actual `Store.ingest`; its native ingestion-to-retirement regression and eight research tests pass. This source prototype does not recompute deterministic features. PP's raw API is generation-specific, its saved prediction endpoint reads local PostgreSQL, and its history-context endpoint still marks linked prior cases unsupported. | A bounded market/time query merges retained and retired generations by origin and generation UUID. Use the same availability cutoff, global ordering and event deduplication on both paths. Prove identical input IDs, exact values, links and recalculated deterministic features across an A/B boundary before and after retirement. Required missing generations or manifests fail explicitly. Report capture gaps. Qualify real PP and production scopes separately. |
| 5. Rebuild dashboard research and evaluate deterministic signals first | Use the actual legacy contracts below as a behavior reference. Build chronological comparisons from verified 15-minute windows and versioned feature/prediction evidence. | Test the actual PP browser at rollover before and after retirement. It distinguishes saved forecast, current estimate, matched historical cases, official outcomes and explicit gaps. Training/evaluation splits by market and time. Optional AI explanation stays a separate contract with paid calls disabled. |

### Checkpoint 3 continuation — November 19, 2026

PP22 deployed the merge of #189 plus the controller binding in #190.
[`0c86b47` exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44623771290),
[controller identity](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44622538113)
and [CD Preprod](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44624765516)
passed their respective scopes. Trial `pp-live-pp-trial-20261119-01` entered
with empty initial A `94107d29-626f-480a-b61a-ce6a10f44301`; the trial-only
structured sync and sealed archive workers each passed host readiness. At this
checkpoint the collector remained OFF and no trial partition had been removed.
After the two timed retirements, stop and fence PP, then archive and verify
the final fresh A by a separately bounded OFF drain that retains its local
partition.


The first PP22 live attempt held before A sealed. The collector stayed on
through one real Polymarket boundary, which had about 36 seconds of quote
delay, and durably kept Coinbase capture moving. The dashboard price display
paused while the Polymarket market was unavailable. The recurring structured
worker stopped after a cloud commit without a local ACK. An exact 50-row
readback reconciled the commit in 3.7174 seconds. The bounded reused-session
25-row fallback acknowledged 250 records in 66.3916 seconds before a second
operation deadline, while the measured arrival rate was about 13.6 records/s.
A final exact readback accounted for the latter 25 remote commits and brought
local and hosted acknowledgements to 763. PP was durably stopped with 5,241
raw rows and 4,888 pending structured records in the original attached A.
No partition was removed or raw archive created. The production collector
setting was restored only after PP OFF. The partial first A is held separately
from the planned final fresh-A drain.

The release gate is now a measured structured-sync rate with margin over the
arrival rate and the unchanged request, cycle and outbox limits. Qualify
client-side transaction batching with exact receipt, revision and projection
parity on isolated PostgreSQL, then verify the rate against the retained
workload through the existing scoped roles before spending another live
admission. Keep the 30-minute seal deadline and the exact retirement
requirements. The Coinbase display gap has its own source repair.
[PP22 live hold and preservation evidence](evidence/pp22-live-initial-a-hold-2026-11-19.json).

The opt-in transaction batching candidate `69af6ef` passed exact CI. One
classified read-only PP comparison used the same 25 acknowledged records and
the same scoped reader with a four-second transport budget. The baseline
reported `ArchiveUnavailable` after 4.369 s. The candidate returned all 25
canonical records in 3.784 s. Earlier wrapper attempts returned no timed
receipt. The classified comparison did not start collection or write records
or acknowledgements. One successful read cannot establish import-and-ACK rate
or qualification for another live window.
[Exact comparison](evidence/pp22-structured-readback-comparison-2026-11-19.json).

The bounded write → verify → ACK test then aimed to drain all 4,888 retained
records with collection durably OFF. Candidate `69af6ef` stopped in the first
50-row cloud import after 4.112 seconds, with zero local ACKs. Supabase logged
transaction timeout `25P04` for the exact writer role during the import's
revision SELECT and confirmed no attempted receipts or revisions committed.
A separate read-only probe spent 0.390 seconds on cold checkout and under
1 millisecond on reused checkout; this did not profile the failed import
transaction. The cloud write can fail with no competing collector. The timing
of individual statements or network waits inside that write remains unknown.
Preserve the 4,888 pending records and hold live rotation until the complete
sync path clears the measured 13.6 records/s arrival rate and operation budget.
[Offline write qualification](evidence/pp22-offline-sync-qualification-2026-11-19.json).

A fresh read-only PP21 inventory confirmed historic live A is verified and still
attached with 28,411 rows, live B is collecting-disabled with its 9,784 rows,
and the writer is OFF with no session or unused authority. All 42,133
acknowledgements remain recorded with no pending entries. A's original 30-minute
seal deadline expired. Neither re-enabling B nor reusing A's earlier permit
starts a fresh A-first trial. Preserve both partitions. A fresh start with its
own qualified scope, or separately approved historical maintenance followed by
a fresh A admission, is required before a live dispatch.

The two-leg candidate binds an exact initial A UUID and an explicit PP-only
finite session. Keep the existing normal 4,560-second ceiling. For this trial
only, a 6,600-second session admits within the final minute before an official
15-minute boundary: 60 seconds before A, 1,800 seconds of A markets, up to 900
seconds for B's first full market, 1,800 seconds of B markets, and 1,800
seconds to finish B's archive and retirement. The remaining 240 seconds cover
scheduling overhead. Actual source delays can still exhaust the lease. Each
seal keeps its own original 30-minute deadline and exact verified-retirement
authority. Hold if a target slot is occupied or safety evidence is incomplete.

The same collector session must keep writing through A → B → fresh A. A late
discovery or missing first quote waits for the next normal poll, and unavailable
data remains visible as such. Check the exact writer and its write advancement,
plus the dashboard and history, around both swaps and both retirement commits.
Record the observed outcomes from the live trial separately from fixture and
read-only verifier results. The isolated PostgreSQL control run passed all eight
selected cases on the combined source, including native two-switch persistence,
the occupied-slot hold, both permit-bound removals and second-leg readback
rejections. The switch fixture simulates the first retirement, and the
permit fixture uses generated archive transport. Live PP remains OFF. Follow
the [two-leg configuration](PP_SEAMLESS_CYCLE_SOURCE_2026-11-19.md) and
[before-and-after dashboard capture](PP_HTTP_HISTORY_CAPTURE_2026-11-19.md)
only after exact CI, a qualified fresh start, matching release controls, two
current archive freeze windows and a fresh production-fence check.

### Legacy dashboard contracts to carry forward

- Review the actual production legacy FastAPI source at `d56b4a7`, separately
  from the older standalone SQLite dashboard. The shipped browser consumes
  RAM state and the `/events` stream for the live Gaussian estimate. It requests
  saved prediction rows from `/history/predictions` and SQLite-backed outcomes,
  evaluation, news and linked cases from `/history/context`. A user needs to be
  able to distinguish a saved Gaussian/ensemble row, a live estimate and
  retrospective context. The older `/api/status` server remains useful as a
  reference for saved ensemble preference and Gaussian fallback.
  [Legacy FastAPI endpoints](https://github.com/JakeMofa/Trading_Bot_Analytics/blob/d56b4a7/backend/app/api.py#L221)
  · [Legacy SQLite query contract](https://github.com/JakeMofa/Trading_Bot_Analytics/blob/d56b4a7/backend/app/dashboard.py)
- Legacy prior cases, forecasts and confirmed outcomes have provenance and
  time semantics worth preserving. Retrospective links are evidence of a
  later association. Preserve the explicit calculation-input links as
  a distinct record. A market-wide latest decision override and latest linked
  context can refer to a different snapshot. PP needs atomic hydration of
  market, feature, forecast and chart state through rollover. It currently
  exposes a Gaussian saved forecast and live estimate, local prediction history
  and unsupported prior-case context. The outcomes schema and ingestion support
  exist. Routine official delayed-outcome reconciliation for live PP still
  needs its own evidence. Classify a forecast without a known outcome as
  awaiting a label rather than manufacturing one.
- The deployed legacy ensemble worker computes deterministic predictions and
  has a separately gated advisor. At `d56b4a7` the worker passes market and
  snapshot IDs in a short summary, plus ensemble probability and components,
  then can write `ai_suggestions`. The optional history argument is unused by
  that worker. The standalone legacy variant that queries up to 200 same-market
  prediction rows is a separate source path. The shipped browser does not
  invoke the advisor, and the FastAPI payload omits the `ai_suggestion` and
  `forecast_15m` fields the browser probes. The deployed service definitions
  explicitly disable OpenAI. Keep paid AI off.
  If later authorized, make the explanation optional and bind it to the
  exact forecast input and model version.
  [Deployed legacy advisor worker](https://github.com/JakeMofa/Trading_Bot_Analytics/blob/d56b4a7/backend/app/run_ensemble_agent.py#L47)
  · [Legacy browser field probes](https://github.com/JakeMofa/Trading_Bot_Analytics/blob/d56b4a7/backend/app/dashboard.html#L478)

For this audit, 25 legacy dashboard tests passed against the exact
`d56b4a7` source with the advisor disabled. Six generated `88c59ac` research
tests passed in this review. Its native test requires a disposable DSN and was
skipped in this rerun. These are source and fixture results. They do not
establish live PP or production dashboard parity.

### Points that matter for the Supabase and PostgreSQL work

- Raw events remain exact compressed files in private Storage with the local
  sealed manifest and hash. Private Supabase PostgreSQL holds structured
  records, receipts and revision envelopes. For research, decode verified
  objects into an isolated queryable workspace. For live calculations, use
  local inputs. Coinbase remains reference data. Official Polymarket US labels
  are separate, with availability and confirmation times.
- A research cutoff uses actual arrival and availability, including the link
  proving when a feature was published. Preserve source timestamps and saved
  IDs, never substitute latest state for point-in-time inputs, and apply a
  separate cutoff to official outcome labels. Legacy saved-history responses omit
  snapshot and evidence links. Carry those in PP instead of inferring saved
  provenance from an old UI label. The initial prototype is
  single-generation, explicitly reviewed coverage and bounded by four raw
  pages and 50 structured revisions. The next proof requires a true
  multi-generation merge and indexed market/time selection or an equivalent
  bounded archive catalog.
- Archive and query tuning continues alongside dashboard parity. Binary results
  reduced protocol bytes in a native fixture, while the matched PP text/binary
  pages showed no elapsed win. [#180](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/180)
  reuses already-checked canonical bytes and saved 71–75 ms per generated
  page. It still needs a matched PP measurement and full-audit margin.
  An isolated local query study found a matching raw cursor index cut the
  generated 57-page sweep from 4.416 s to 0.740 s with identical row/page
  hashes. The same sweep on the full local schema fell from 4.613 s to
  0.761 s with identical hashes. The index added about 4% bulk-insert time
  and 15% WAL in the generated write trial. The tested outbox index did not
  show a material improvement. Profile the actual PP raw plan and local
  inventory separately. If PP reproduces the raw scan, qualify a sealed-child
  index to keep its write cost off the active generation.
  [Local retention query study](PP_LOCAL_RETENTION_QUERY_STUDY_2026-11-19.md)
  Keep the 50-row sync write configuration
  until separate 75-row throughput and exact acknowledgement evidence.
- The audit timing report and independent raw restore tooling in
  [#179](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/179) are qualified
  on generated data. The reader-export-to-offline-restore path covered 57
  objects / 28,411 rows with the primary path unavailable, and rejected a missing
  restored object. A separately controlled live backup destination, an actual
  independent PP copy/restore and Grafana integration remain separate. No extra
  PP data copy or service activation is required by this roadmap entry.

## November 19 UTC — offline A/B/fresh-A admission planning

A source-only planner validates exact official quarter-hour pairs, distinct
A/B/fresh-A generation UUIDs, both unchanged 30-minute seal deadlines and the
existing 4560-second lease cap. Six tests pass. The earliest aligned full-window
schedule needs validity past 5400 seconds; mid-market alignment can increase the
shortfall. The current market-pair profile never rotates B, so every plan remains
HOLD even when shorter proposed readback reserves fit. No route/profile/lease/
guard/retirement policy or runtime operation changed. A separately reviewed
explicit OFF/re-admission and exact-B continuation is required to rehearse the
second leg without extending the cap. [Evidence and continuation scope](PP_REHEARSAL_ADMISSION_2026-11-19.md).

## November 19 UTC — canonical exact-read byte reuse source candidate

A narrow source candidate reuses the exact expected serialization and canonical/
receipt-validated original envelopes for the existing full byte comparison and
size charge. It preserves the original receipt, origin, checkpoint, newer
revision, current projection, read-only and deadline checks. Matched generated
PG17 proof with text results/fresh connections/indexed latest measured full
500-row reads at 292.919→218.404 ms (G=0) and 290.744→219.630 ms (G=1), with 32
successful full reads and 22 matched corruption/scope guards. This is source
qualification only; no PP/prod host, deployment, cloud or runtime change.
Native timing does not establish PP's needed full-audit reserve. Exact-source CI,
matched PP first-page comparison and actual full-audit margin remain unqualified.
[Decision, reproducible harness and evidence](PP_READBACK_CANONICAL_BYTE_REUSE_2026-11-19.md)

## November 19 UTC — source-only PP snapshot binding and chart coverage fix

An independent parity audit reproduced a PostgreSQL read-committed hydration
race: a calculation committed between the feature and forecast SELECTs, yielding
different snapshot IDs. A separate regression showed a newer feature without a
forecast borrowing an older forecast. The candidate reads the latest feature
and its exact saved forecast in one statement, retaining null/abstaining results
and exact decimal decoding. It also makes the chart display the server's
`truncated` warning when the bounded query omits earlier ticks.

All 23 focused native PostgreSQL 17.2/application/SSE/dashboard tests passed with
restricted app/lifecycle logins and no skips; the full backend run passed 342
tests with 54 environment-dependent skips. A generated 10,001-pair warm-query
comparison used existing indexes, with 0.089 ms median / 0.271 ms p95 for the
linked read versus 0.222 / 0.363 ms for the old two reads. These local timings do
not establish PP runtime latency. [Reproduction and limitations](PP_HYDRATION_CONSISTENCY_2026-11-19.md).

This source-only fix was staged during the PP21 freeze; source integration
follows its explicit unlock. No schema, release, host, cloud, collection or AI
activation changed. Official outcome
reconciliation, deterministic replay, evaluation/context/case retrieval and
ensemble/AI migration remain separate application parity work.

## November 19 UTC — source-only point-in-time outcome proof correction

The bounded research prototype's initial flat outcome fixture did not match
`Store.ingest`/`_protect` wrappers. An actual ingestion regression reproduces
the failure on `88c59ac`. The source-only correction binds wrapped data and
provenance to the protected evidence and checks event identity/result/exact
final value. Eight tests pass without skips on disposable local PostgreSQL
17.2, including independent outcome cutoffs and identical application labels
before sealing and after generated raw partition DROP/authenticated archive
readback. [Scope and limitations](PP_POINT_IN_TIME_RESEARCH_PROTOTYPE_2026-11-19.md).
No API wiring, PP/production release, cloud/host operations, real collector,
paid AI, retirement authority or merge is included. Real outcome reconciliation,
whole-market coverage and application historical parity remain open.

## PP19 retained A audit, November 19 UTC

PP19 `5efc4bb` passed [exact source CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44502994609)
and [preprod deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44504027993).
[Live-profile entry](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44504441451)
failed at the 1 GiB available-memory floor on the 2 GiB VM. After confirming durable OFF and an empty pending outbox, the operator
stopped the PP calculation and lifecycle services already covered by the recovery operation. The original headroom guard passed and
[generated service restoration](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44504872224) succeeded.
Collection remained off. A separate read-only audit used the exact image, existing local reader, GET-only raw archive identity and
read-only structured transactions. Reusable history sessions were enabled only in that one-shot container.

**Raw A passed. Structured A remains on hold.** All 57 archived objects (3,623,081 compressed bytes) were authenticated, decoded
and compared with retained A. Inventory took 16.875 s, raw read/decode 25.946 s and local comparison 18.803 s. The first
500-row structured page returned `archive_unavailable` during projection verification. The page took 4.712 s; its latest-receipt
phase took 2.051 s and exact revision reads took 1.143 s. The underlying SQLSTATE was unavailable. The audit ended after 67.510 s
(72.558 s including container startup and exit), with 172.490 s remaining, 60 logical requests and 4,428,956 logical bytes charged.
The overall deadline, request and byte caps did not exhaust. These timings do not establish the cause of the earlier PP18 HOLD.

At 10:24:57 UTC A remained attached with 28,411 rows, B retained 9,784 rows, the PP outbox held 42,133 acknowledged structured
rows and zero pending. The collector was durably OFF with no session. Audit container and staged credentials were removed.
The outstanding qualification is exact structured receipt, revision and projection verification across all 63 pages under the
existing per-page limits. Reproduce the first page and compare the latest-receipt query plan before scheduling a new bounded audit.
The original 30-minute verdict remains failed; a future audit cannot authorize deletion or establish concurrent B collection.
[Sanitized timing and reconciliation](evidence/pp19-retained-a-readback-2026-11-19.json)

## November 19 UTC — PP18 observed switch, retained A, early B stop

PP18 pinned source `74a850bc` observed A→B, and raw A verification covered
28,411 rows / 57 chunks in **498.625812s** after 08:30:04.617214 seal. Full final
verification returned **HOLD `archive_limit`**; A stayed attached, with no
retirement. The 247.855136s ticket→container-die interval includes startup and
finalization; the exhausted dimension and dominant phase are not established.

The required 30-minute B run **FAILED**: durable OFF 08:50:36.853109 after
`ownership.lease_lost` and lifecycle-role connection saturation, only
**20m32.235895s** after A seal. B retained 9,784 raw rows. Post-OFF drain completed
with A 31,162/B 10,971 structured ACKs, zero pending, both workers OFF and final
DB sample 08:56:09.912353. No B archive/retirement success is claimed.

Independent 690-payload audit reports publication integrity **PASS** and strict
numeric switch continuity **INCOMPLETE**. First post-bracket sample lacked
forecasts; saved/live numeric recovered 08:30:25.738910. Truthful stale-reference
abstentions, UI age suppression, rollover empty charts and  91.281s observer gap
remain explicit. API sampled latency and DB/WAL counters do not prove continuous
feed freshness or CPU/RSS/headroom; only preflight disk-free was measured.

[Full qualified observation](PP18_COMBINED_OBSERVATION_2026-11-19.md) ·
[Sanitized combined evidence](evidence/pp18-combined-observation-2026-11-19.json).
Next gates are lifecycle connection-budget/lease continuity and bounded full-path
verification qualification. No legacy/prod, trading, deployment, setting or
retirement authority follows from this docs-only milestone.

## November 19 UTC — measured cold-readback followup, documentation only

PR #164 merged at `a4e39d1` after exact green. Additional research remains separate:
no further source, profile, permission, host or live-operation change. The hosted
read-only EXPLAIN for a retained 500-ID scope uses the existing receipt/revision
primary keys; cumulative SQL timings mix page sizes and are not full-path latency.
Runtime-role SET ROLE was denied, so the plan is explicitly connector-role only.

An isolated native PG17.2/psycopg3.2.13 benchmark completed 36 matched 500-row
reads, 12 negative checks and two exact deployed-query codec probes under the
unchanged four-second cap. Narrow binary result format reduced measured
revision PostgreSQL stream bytes by 48% and full structured readback by 32%,
including a B-replacement case. This is not a PP speedup or full-retirement proof.
The fixture was stopped. No new application implementation was added.

The release-supplied 2.499–3.393s rich-page timings imply 187.425–254.475s for 75
pages against 240s before raw/local work. Reserve remains unknown. Recommend a
separately qualified four-call full-path text/binary PP probe bounded to 25s,
then consider reuse only after explicit retirement-path wiring/qualification.
Release ownership, all checks/deadlines and VM-local live predictions remain.

[Concise recommendation and exact probe](PP_READBACK_BENCHMARK_HANDOFF_2026-11-19.md) ·
[Native benchmark](COLD_READBACK_PERFORMANCE_2026-11-19.md) ·
[Hosted baseline](evidence/hosted-readback-baseline-2026-11-19.json)

## November 19 UTC — hosted candidate reconciled with PP18 source

The cold-history candidate was reviewed against preprod `7338c057`, preserving
both the hosted research and Coinbase timing evidence. Default API construction
registers no structured-history route; the optional reader remains unconfigured.
No workflow, cloud setting, deployment or pinned PP18 runtime changed.

The reconciled backend passed **372 tests, 46 explicit skips**. A fresh disposable
local PostgreSQL 17 fixture passed **75 combined cold-reader/shared history
transport tests, three unrelated fixture skips**, including exact envelope
readback and receipt metadata bounds; its owned server was stopped. These local
checks do not qualify hosted credentials, live activation or sustained headroom.
Exact source CI remains a separate merge gate.

## November 19 UTC — cold-history edge-case review and bounded dispatch

After reconciling preprod `74a850b` (including the separate rollover fix), the
full pinned backend passed **365 run, 319 passed, 46 explicit fixture/platform
skips**. All qualified cold-component file hashes remain unchanged. This merge
preserves both workstreams and performs no live rollout.

The source-only candidate in PR #164 passed [exact-source Linux CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44480584156)
at `5a44c7f`, including backend, dependency, controls, PP foundation and PostgreSQL
lifecycle jobs. It closes three reproduced edge cases:
receipt metadata is budgeted and suppressed in SQL before transfer, the page
clock includes manifest/validation/copy work with remaining-budget handoff, and
API admission happens before a dedicated cold worker receives work. HTTP
cancellation cannot release the slot while the source is still active; shutdown
and rejected submissions have cleanup coverage. Live/local endpoints use their
existing worker path. Source default remains OFF and no runtime injects the route.

Full pinned backend: **362 run, 316 passed, 46 explicit platform/fixture skips**.
Separate native PostgreSQL17 qualification: **75 run, 72 passed, 3 unrelated
app-fixture skips**, including 13 generic history/import/reuse tests and six
cold-source tests. Native proof corrupted each of five receipt text fields to
1MiB and tested aggregate overflow across two rows; over-budget fields and
envelopes returned NULL before client transfer. Temporary databases were stopped.
The 256KiB envelope and 256KiB receipt-text budgets are separate; fixed row,
protocol and TLS overhead are additional. No hosted-role or PP/prod qualification
follows from generated tests. [Source/test evidence](COLD_STRUCTURED_HISTORY_CANDIDATE_2026-11-19.md).

The user-requested deeper read-only navigation is complete within the defined
project/catalog scope: all 31 integration overviews and 31 linked public docs,
plus private database details, safe Auth/template pages, Storage/Realtime,
observability/advisors and project settings. Secret, personal-data, mutation,
setup and recursive-global-doc boundaries are explicit. The browser observes
Grafana as a third installed integration; this research made no installation.
The specific function advisor finding was classified using read-only metadata
and official PostgreSQL source, without invoking or changing the function.
Four unindexed-history-FK suggestions call for query-plan review, not blind DDL.
The release chat received scope, findings and tested-source progress and
continues its rollover/archive work separately. No live cloud, collector or
retirement action was performed here.

[Deep navigation and 31-card assessment](SUPABASE_DEEP_NAVIGATION_2026-11-19.md) ·
[Prioritized next uses and advisory nuance](SUPABASE_NEXT_STEPS_2026-11-19.md) ·
[Function metadata](evidence/supabase-function-advisory-2026-11-19.json).

## November 19 UTC — hosted Supabase integration investigation and local candidate

Parallel research combines PR #157's dashboard audit, PR #155's actual PP
receipt-read measurements, PR #159's default-off generated reuse qualification,
current hosted read-only SQL and official product documentation. The existing
uncommitted cold-history prototype was found and its six offline tests rerun
successfully; its original worktree remains intact. Reuse this design for the
structured-history application gap rather than start another archive engine.

At 06:52:08 UTC exact read-only SQL counted 5,268 PP receipts and 400 immutable
revision payloads; concurrent release-owned backfill can change these counts.
All twelve private history tables had RLS, with zero replication slots. No
separate structured-reader SQL role was observed. At 06:52:35 UTC raw catalog
metadata counted 980 objects/339,576,344 bytes, not verified object contents.
These snapshots establish neither complete backfill nor production qualification.

Current official Pipelines FAQ (updated November 16) lists public-alpha
BigQuery/ClickHouse/DuckLake/Snowflake, superseding the older private-alpha,
BigQuery-only result returned by documentation search and repeated in the prior
prototype research. Project entitlement still needs independent verification.
Managed analytics does not replace the existing receipt-bound archive contract.

Decision: keep live RAM/local PostgreSQL on each VM, private background structured
history and authenticated raw Storage. Build one default-off bounded structured
cold-reader candidate with a separately scoped SELECT-only identity, trusted
manifest selection and explicit coverage. The local candidate ran 65 affected tests: 51 passed and 14 existing
full-application/history fixture skips, including four native PostgreSQL17
cold-reader tests. Its optional API hook accepts server-registered queries,
requires scope-bound continuation and limits concurrent reads. The route is
absent by default; no runtime profile injects it. Hosted grants, deployment, real payload comparison,
production support and raw disaster-recovery proof remain OPEN. The release chat
continues to own collection, backfill, deployment and retirement; this milestone
performs no cloud writes or live control actions. No merge/deploy is implied.

[Candidate and validation](COLD_STRUCTURED_HISTORY_CANDIDATE_2026-11-19.md) ·
[Measured investigation](HOSTED_SUPABASE_INVESTIGATION_2026-11-19.md) ·
[17-capability matrix](SUPABASE_INTEGRATION_MATRIX_2026-11-19.md) ·
[Browser coverage](SUPABASE_BROWSER_CAPABILITIES_2026-11-19.md) ·
[Timestamped evidence](evidence/hosted-supabase-investigation-2026-11-19.json)

## November 19 UTC — offline Coinbase delay diagnosis and timing candidate

The07:10:14pp.17 sample had40.960s source→application-dequeue delay and only0.671s
receipt→API delay. Event IDs advanced during the incident;515rawprices drained
across40.498receipt-seconds but15.529source-seconds. Serial sink backpressure is
supported as an inference, not a proven attribution to local DB vs upstream/TCP.
A reconnect or packet loss is not established by the later trade-ID jump.

A separate defaultOFF `TRADEBOT_PP_COINBASE_TIMING=true` candidate adds bounded
parser-ingress/dequeue/actual-worker-save timing and fixed reconnect diagnostics.
It preserves every received raw tick, original timestamps, durable ordering and
existing reconnect limits. Seven focused tests plus344backendrun/40explicit skips
passed; actual loopback fragmentation/heartbeat/slow-save coverage passed.
No release, live connection or market endpoint changed. Exact source Linux CI and
any future enabled-run evidence remain separate requirements.

[Diagnosis, official references and measurement contract](PP_COINBASE_TIMING_DIAGNOSIS_2026-11-19.md)
and [captured offline evidence](evidence/pp17-coinbase-lag-0710-offline-2026-11-19.json).

## November 19 UTC — genuine new pp.17 immutable capture verified

During the authorized live trial, an independent read-only check compared the
first50acknowledged PP rows beyond the historical cutoff12789: IDs13595–13644,
created07:06:09.098333–07:06:13.193928UTC. All50original envelopes matched cloud
receipt-backed canonical bodies exactly (60,800batch bytes,
SHA256`a793c776d58dbdf8bc235ebfc4fdbf2b06819cf987a3a8ec7cc63804c17b626c`).
The sample includes32current-price revisions,17candles and1market. The actual
recurring worker was running with revision captureTRUE and session reuseOFF on
exact pp.17 source1c753c6/image6f76adb3. Collector/session wereON and new committed
outbox IDs advanced14503→14511during the comparison. This verifies that original
new price revisions remain recoverable while later writes continue.

The check used one authenticated cloud read and changed no cloud/local data,
ACK or cursor. Owned-oneoff/credential staging cleanup passed and its controller
lock was released. Historical5268/5268recovery plus this new-write sample now
satisfy the structured-envelope checkpoint. This sample covers input/market
revisions; whole-generation raw archival/retirement, forecast freshness and
sustained sync headroom remain separate live-trial gates.

[Exact new capture, types, identities, hash and concurrent progress](evidence/pp17-new-live-envelope-capture-2026-11-19.json).

## November 19 UTC — actual pp.17 retained-A envelopes fully recovered

On exact pp.17 `1c753c6`, generated CD44474562747 and ready-off44474879676 passed.
Fresh PP inspection confirmed A UUID`2f5ab434-14c0-4a61-8b8e-145c9a05f0e6`,
collectorOFF/no session,5268acknowledged/0pending rows, IDs7314–12789. Local-only
inventory bound5268canonical envelopes across106pages/8,309,756batch-encoded bytes
and streamSHA256`ca1c43921214fb97de475dff132d2194aae6398332a55ecc29b59bda436d4431`.

The exact-scope receipt-backed repair **PASSED** in207.372s/212cloud operations;
every appended envelope received independent authenticated readback. It changed
no localACK or projection and issued no retirement authority. A separate complete
application readback then downloaded and compared **5268/5268** original envelopes
in82.600s/106new cloud operations. Independent SQL additionally hashed all8,304,382
canonical stored-envelope bytes (newline-delimited stream), matching the local
SHA exactly, with0missing/changed receipts. The difference from batch bytes is
array/separator overhead, not missing evidence.

Both bound root operations exited successfully after owned-oneoff and temporary
credential cleanup; the controller lock was released. The release owner then
began its separately authorized live trial. No post-trial OFF snapshot is claimed.
The repair used the initial default fresh-connection pp.17 transport; optional
reuse is merged as a separate default-OFF source candidate and is not deployed. Raw A remains local:
structured recovery alone proves neither raw archive recovery nor safe retirement.
Genuine new-write capture validation follows actual live acknowledgements.

[Exact release, scope, readbacks and independent whole-body hash evidence](evidence/pp17-exact-envelope-backfill-2026-11-19.json).

## November 19 UTC — hosted history research and cold structured page candidate

The original research used older hosted Pipelines documentation. The expanded
review above supersedes its BigQuery-only/private-alpha statement: the current
FAQ lists four public-alpha destinations with organization-dependent access.
This remains outbound analytics, not the local-PG → private history_v2 verified
envelope/receipt import. WAL/replica identity, replay and lifecycle-delete semantics
need separate qualification. No replication slot, RPC, Data API exposure, grant,
S3 key, paid feature or cloud setting changed.

The actual application gap is an explicit structured cold-read contract:
raw.events archive pages and local prediction history exist, but immutable
structured revision reads are only a lower transport operation. A small local
prototype now pages independently reviewed exact IDs/hashes, one PP origin/
generation/entity/market, at most 50 records/256 KiB/four seconds. It preserves
original decimals/timestamps/NULLs and revisions; missing/corrupt/unavailable
rows fail, and page coverage never implies complete market history or retirement
authority. No API wiring, live credential use or production support is added.

[Research, executable/test contract, product choices and freeze limits](HOSTED_HISTORY_INTEGRATION_2026-11-19.md)
records remaining reader-grant/discovery/manifest/browser/performance gaps.
Generated two-page tests passed; this is an offline candidate, not runtime
acceptance. PP/production hot reads and durable outbox/receipt/ACK gates stay
unchanged. Privileged service/operator/Studio/SQL/Storage owners remain possible
mutation paths; full holder inventory and human freeze attestation are OPEN.
Do not infer an administrator freeze from narrow reader RLS or dashboard settings.
The release owner unlocked source-only merges for PRs 157–160 while the
installed pp17 runtime stays pinned; runtime/cloud controls remain frozen.

## November 19 UTC — independent dashboard evidence acceptance candidate

A local offline evidence audit now distinguishes current-market numerical saved
forecasts/live estimates, truthful abstentions, unavailable output and stale or
unbound output. Existing `live_observe.py` counts distinct prediction IDs and a
nonempty history list; those checks alone do not prove any numerical forecast,
market binding or fresh model input. This supplementary audit requires original
state fields and reports integrity separately from numerical acceptance. An
honest abstention can pass integrity while numerical evidence stays INCOMPLETE.

[Executable and evidence contract](PP_DASHBOARD_EVIDENCE_2026-11-19.md) documents
UTC source/input/feature ages, exact snapshot binding, the dashboard's 10-second
live-tick limit and before/after writer-generation observation brackets. Missing
richer payloads cannot be reconstructed from ID-only observer reports. A later
actual-run audit exposed small cross-host clock offsets: input/forecast ages now
use API generated_at, while operator-minus-server deltas remain separately
disclosed and out-of-band delivery/clock qualification stays incomplete. No rendered
browser display, raw archive correctness or retirement authority is implied.

The separately authorized temporary local conductor records allowlisted fields
from its existing API responses only, with latency/source SHA/UTC/monotonic time;
it adds no API requests or host configuration. Its pure wrapper was compiled and
tested for one inner request/one captured record without running the conductor.
The committed helper remains offline and the deployed observer/runtime are
unchanged. Generated fixture tests cover stale/prior-market forecasts, honest
abstain, missing evidence and exact decimal preservation. Real combined-trial
acceptance remains OPEN until run evidence is processed; preserve the pp17
runtime release freeze. The release owner unlocked source-only merges for
PRs 157–160; this candidate does not promote or alter the installed runtime.

## November 19 UTC — Supabase dashboard audit, observation only

Completed a read-only page-by-page dashboard inspection covering database schema,
functions/triggers/types/extensions/indexes/publications/policies/migrations,
storage and signing metadata, Auth settings, services, metrics/logs and integrations.
[Sanitized coverage, baselines and limitations](evidence/supabase-dashboard-audit-2026-11-19.json)
records which pages actually loaded; it contains no keys, DSNs or user identities.
No project configuration, data, credentials, deployment or paid feature changed.

**Decision:** retain local RAM/indexed PostgreSQL hot reads and explicit background
Supabase history/raw retrieval. The last-day overview showed CPU 2%, disk 21%,
IO balance 99%, peak 8/60 connections; recent raw HTTP examples took 893–972 ms while
legacy public SQL means rounded to 0–1 ms. These are different windows/workloads,
not a PP throughput benchmark, but reinforce measuring connection setup,
round trips and exact receipt/object verification before adding services.
Current connection reuse evidence below remains the actual bounded PP comparison.

**Followups remain OPEN, with no changes during the pp17 freeze:**

- Review Data API automatic new-table exposure (ON) and the single exposed
  function; current tables 0/22 exposed and history_v2 explicitly unexposed.
  Preserve RLS, scoped roles and exact reader permissions.
- Compatibility-review database SSL enforcement (OFF) and network access
  (all IPs). Auth signup is ON, email confirmation ON, anonymous signin OFF;
  Captcha and leaked-password checks OFF. Review machine-token renewal and
  security hardening independently, without breaking the qualified worker.
- Investigate 1.19 GB memory commitment flagged Severe versus 395.83 MB usage on
  Nano. The UI offers Micro/1 GB as a same-price Free Upgrade; this is a capacity
  option requiring review, not proof of a network-speed fix or permission to
  resize. No replicas or additional compute services are justified yet.
- Verify raw-object recovery separately: seven daily physical DB backups are
  visible, but Supabase explicitly excludes Storage objects. A database restore
  is not a raw archive recovery proof.
- Classify error/warning rates against deliberate permission tests. Record PP
  phase latency, rows/bytes/page, request count, reconnects/retries and exact
  receipt/hash correctness for any optimization. Keep deadlines/retirement gates.

Cron/Queues/Webhooks are not installed; Edge Functions and publication tables
are empty. New Compute is inaccessible private alpha; Analytics/Vectors show
empty private-alpha screens. Log drain cards display Additional $60. None was
activated. Database IOPS/throughput/connection/disk panels failed to load;
Data API last-hour metrics had no data. Catalog searches for dbt/stack/event
returned no results, which is a UI coverage limit, not a universal capability
claim. Full Auth subpages, restore/PITR and secret material are outside this audit.
This docs-only milestone does not close PP qualification or authorize promotion;
The release owner subsequently unlocked source-only merges for PRs 157–160;
runtime/controller/cloud mutation restrictions remain in force.

## November 19 UTC — default-OFF PP history session reuse candidate

A separate source candidate recognizes only explicit
`TRADEBOT_PP_REUSE_HISTORY_SESSION=true` for the restricted recurring PP worker.
No Compose profile, controller, release flag or deployed pp.17 transport changes.
The absent flag preserves the current fresh-connection path; malformed flags HOLD.
The opt-in owns one physical session, admits no simultaneous checkout or waiting
queue, revalidates private DSN/TLS/role bindings on every borrow, and leaves all
transport identity checks and four-second request caps intact. Each import and
fresh readback uses a distinct committed transaction. No old transaction or
snapshot survives checkout. Errors, unfinished transactions and deadline expiry
discard the session without ACK/retry; ordinary receipt reconciliation remains
responsible for ambiguous commit recovery. Valid password rotation reconnects;
unsafe bindings HOLD. Idle30s/lifetime300s eligibility bounds require
reconnection on the next checkout; shutdown closes the single retained session. No new dependency or cloud privilege is added.

Generated PostgreSQL17 full-path comparison includes local selection, projection/
receipt/envelope commit, separate authenticated readback, localACK and exact
100-envelope/checkpoint comparison for each arm (two50-row pages). At100ms per
observable SQL wait and200ms connection setup, cold took5.447s (18.36ACK/s,
four physical sessions) and reuse4.837s (20.67ACK/s, one session). Both completed
four distinct committed transactions and100 exact ACKs/envelopes. Fault injection
proves precommit rollback, lost commit response, wrong-role rejection, discard/
reconnect and idempotent receipt recovery without premature ACK or duplicate
checkpoint counting. Ten session unit tests and the existing binding/service
checks and all13 native history/transport tests passed; full local pinned backend
331 run/40 explicit platform/environment skips passed. Exact Linux CI and any future PP activation/full-path measurement
remain required. This is separate from the actual PP receipt-read comparison;
its40.17% read-only improvement is not a measured full-sync improvement.

[Generated full-path evidence](evidence/pp-session-reuse-full-path-generated-2026-11-19.json).
No host action, PP/cloud write or preprod merge was performed by this candidate;
initial pp.17 evidence and retained-A backfill continue on the default path.

## November 19 UTC — PP controller bound for revision capture and sealed-window verification

Combined source `3adbc3a` passed exact CI 44472117753. The old PP session closed with collection OFF. An installation check and dedicated deployment identity confirmed the installed controller SHA-256 `a72679fde847b69ab7e84671e34b3bdc0464791d3ddf16502adc37a12511f7fe`. The PP deployment profile now references that proof. The combined application release, repair of 5,268 historical structured envelopes, live switch and verified retirement remain distinct qualification steps. [Controller identity evidence](evidence/pp-controller-identity-2026-11-19-a72679fd.json)

## November 19 UTC — PP archive reader qualified with real private Storage

The dedicated history reader used the pp.16 image and four scoped credential files, then authenticated and verified a 64,139-byte PP object against its SHA-256. The private bucket hid an existing foreign-origin key and returned an empty listing. It rejected upload and replacement. A move and a batch delete left the 74-byte synthetic witness at its original key with its original checksum and version. The writer and reader have separate identities. PP retained the witness and its earlier benchmark objects. The operator installed the four reader credentials and root-owned proof before binding the reader to a release. Application retrieval following actual PP partition retirement remains a separate gate. [HTTP and catalog evidence](evidence/pp-storage-reader-qualification-2026-11-19.json)

## November 19 UTC — actual PP connection reuse comparison, read path only

A bounded PP-only test used the restricted history identity to read the same50
already acknowledged A receipts (IDs7314–7363) in four alternating cold/reused
pairs. It ran on pp.16 source8b31c36, while collection and recurring workers
were OFF. Every operation used a separate read-only transaction with the existing
four-second cap, identity checks, and prepared statements disabled in both arms.
Each result matched all50 local receipt hashes and exactly18,000 canonical
metadata bytes, SHA256 `8603b9c455a7b89460b6eb2c2bebf80f99ea3f711396ca0812fe0088e9dd7b28`.

Cold requests averaged632.35ms:324.41ms connection setup and306.58ms transaction/
receipt readback. Reused requests averaged378.34ms including their first physical
connection setup, a40.17% elapsed reduction. The three already-warm reused reads
averaged288.20ms, a54.42% reduction against the cold mean. The read transaction
itself averaged287.07ms when warm; connection reuse removed setup rather than
eliminating receipt verification. Five physical connections served eight separate
transactions. Interface RX/TX counters include TLS/authentication/protocol traffic,
not merely the18,000-byte canonical result.

This is a small actual remote **receipt-metadata read** comparison, not full
sync/import throughput, envelope-payload recovery, localACK capacity, or concurrent
collector performance. No cloud table, outbox, ACK, checkpoint, raw generation,
released transport or policy changed. The owned oneoff and staged local credential
were removed and the controller lock released before the release owner's window.
Complete exact source/byte identities, timings, metadata and scope are preserved in
[evidence](evidence/pp-read-connection-comparison-2026-11-19.json).

## November 19 UTC — archived-history reader access inventory

Live read-only inspection found **zero** Supabase Auth users tagged as the PP archived-history reader, **zero** matching reader Storage policies, and **one** distinct archive writer. On deployed pp.16 the four reader credential files, root proof and release authority marker were absent. The running API had zero reader mounts and no archive writer credential. The collector remained OFF. Fresh generated PostgreSQL 17 tests proved the reviewed policy restricts reads to the PP origin and denies list/insert/update/delete even with a deliberately permissive secondary policy. Actual reader HTTP permission and post-retirement application history remain unqualified.

The existing Admin Auth helper now supports `--purpose history-reader`, emitting a separately named private credential stage and verifying the reader role in the creation response. Fourteen generated provisioning tests passed. Actual provisioning requires a dedicated confirmed machine Auth identity, its two-UID reviewed private Storage policy, an independent authenticated GET and mutation-denial proof, and a marker bound to the exact deployed SHA/image. No identity, policy, live data or running service changed during this inventory. [Operator procedure](../../deploy/preprod/PP_ARCHIVE_IDENTITY_PROVISION.md)

## November 19 UTC — exact PP revision backfill and persistent capture candidate

The restricted structured profile explicitly opts into immutable revision capture
with `TRADEBOT_PP_RETAIN_REVISIONS=true`. Both recurring and one-shot imports
retain receipt-bound canonical envelope bytes atomically; authenticated readback
now also verifies those committed bytes before local ACK. Missing opt-in keeps
the adapter default OFF; malformed opt-in fails closed. The API, collector and
ordinary lifecycle profile receive no additional credentials or cloud flags.

`python -m postgres.pp_revision_backfill --generation-id UUID --through-id ID`
provides a local-only inventory of already acknowledged PP envelopes. Its exact
count and SHA256 must be reviewed before a separate `--execute --expected-count N
--expected-sha256 SHA` invocation, with explicit
`TRADEBOT_PP_REVISION_BACKFILL=true` and capture opt-in. It requires the existing
restricted lifecycle/history mounts and PP one-shot identity, never admin keys.
The reviewed upper ID is mandatory; newer local rows are outside the repair.
Each <=50-row/256KiB page checks existing exact receipts, appends original bytes,
then independently reads and matches every envelope. Whole-scope limits are
10,000 rows, 512 pages, 64MiB of envelopes and 1,800 seconds; each cloud operation
retains its four-second deadline. No local ACK, projection, checkpoint, raw or
retirement mutation occurs. Partial cloud commits remain retained; reconciliation
and idempotent replay use the same reviewed count/digest, with no guessed cursor.

Source qualification includes a generated 5,268-row/106-page repair, corruption,
changed scope, outage/partial-commit replay, deadline, local acknowledgement and
origin guards. Isolated PostgreSQL17 exercised receipt-bound multi-page replay,
exact original decimal bytes and unchanged current projection/checkpoint. Three
native PostgreSQL17 tests passed; generated25-row authenticated readback with
100ms round trips took0.853s including committed envelope verification (import
1.516s), not live pooler performance. Local pinned-backend suite314 tests passed
with36 explicit environment/platform skips; deployment controls190 passed with5
platform skips. Full exact-source CI/release and the real bounded backfill/capture measurements remain
required. No host/cloud operation was performed by this source milestone; cloud
migration state is recorded separately by the operator. Safe live removal and
complete A/B verification within30minutes remain independent open gates.

## November 19 UTC — measured PP → Supabase raw transfer passed

Ten synthetic objects matched the ten compressed chunk sizes measured from the 4,845 retained A events. Uploading 620,549 bytes took **5.105 seconds**, immediate authenticated byte-for-byte readback took **8.612 seconds**, and a second authenticated readback took **0.450 seconds**. Total elapsed inside the probe was **14.564 seconds** across 31 requests, including machine authentication. A separate private catalog query matched all ten keys and lengths. The test objects remain in their isolated synthetic generation.

PP stayed on pp.16 with its collector OFF and no pending structured records. The benchmark used the existing PP Storage identity and ordinary egress. The one-shot container was removed. These measurements qualify transport for this fixture’s size. The actual raw generation has not been sealed or retired. A real two-market run still needs simultaneous dashboard/prediction freshness, new structured arrivals and acknowledgements using the 50-row service, raw archival and A’s complete retirement/replay evidence. Historical revisions and retirement authorization have separate gates.

[Exact scope](evidence/pp-raw-transfer-scope-2026-11-19.json) · [Per-object timings and reconciliation](evidence/pp16-raw-transfer-result-2026-11-19.json)

## November 19 UTC — 50-row recurring synchronization deployed on PP

Release `v0.2.0-pp.16` runs on PP at `8b31c369d8576bc829805e8764d0b2a3a23dbb44`. [Exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44462245847), [publication](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44464395647), [manual deployment](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44464522646) and [ready-off transition](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44464821715) passed. The deployed API/SSE and schema smoke used generated data. A separate read-only PP query confirmed no collector session, zero pending PP structured records and no collision with the proposed synthetic Storage generation. The reserved cloud prefix contained zero objects. The temporary private runner deregistered.

The existing 5,268 structured records were verified on pp.15. The installed 50-row change requires fresh runtime evidence when new records arrive. Representative raw PUT/GET timing and the combined live collector / prediction / dashboard / archive run remain open. [Deployment and bounded preflight evidence](evidence/pp16-ready-off-2026-11-19.json)

## November 19, 2026 UTC — recurring structured drain clears all retained A rows

On PP release `v0.2.0-pp.15`, the installed recurring worker acknowledged **5,243 A records across 210 pages in 431.490 seconds (12.15/s)**. The slowest page took 2.677 seconds. The run ended with zero retries, zero holds and zero pending records. The operator stopped the idle worker and confirmed it was OFF. Independent Supabase and PP queries matched all 5,268 origin/generation-scoped outbox IDs and content hashes, including 25 acknowledged by the preceding probe. The structured checkpoint reached ID 12789.

The most recent retained live interval created 3,738 outbox records in 282.031 seconds (13.25/s). The measured 25-record worker drained slower than that arrival rate. Collection remained OFF for the transfer, so concurrent headroom remains open.

With the collector OFF, a read-only pass packed A’s 4,845 raw events into 10 chunks totaling 620,549 compressed bytes in 5.299 seconds. Each chunk held 47,101–66,029 bytes. These bytes stayed in memory on PP. The available live raw worker accepts only sealed generations, and the synthetic Storage probe has a much smaller fixed payload. Representative raw upload/readback time and full seal-to-retirement time remain open. The A/B switch and deletion were held.

[Measured page durations, raw sizes and reconciled digest](evidence/pp15-recurring-drain-2026-11-19.json)

## November 19, 2026 UTC — real PP structured page verified in Supabase

Release `v0.2.0-pp.15` from `7175fc60fbb4d06caa8fb47f41221d34783d3d23` passed [exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44441802100), [publication](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44442308753), [PP CD](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44442439908) and [ready-off](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44442754589). API/SSE and schema smoke passed on generated data. The authorized structured probe then used real retained PP records while collection was OFF.

- All 25 records (IDs 7314–7338) passed authenticated projection and receipt readback. PP acknowledged exactly those IDs. Its pending count fell from 5,268 to 5,243. An independent Supabase query found 25 distinct receipts for the exact origin and generation, previously zero, and checkpoint 7338.
- Docker process elapsed time was 5.954 seconds (4.20 records/s). End-to-end controller time, including SSH and container management, was 9.265 seconds (2.70 records/s). These timings cover one cold invocation. Sustained drain throughput and headroom over live arrivals still need measurement with the persistent worker.
- The raw A generation remained local. PP has yet to demonstrate the complete seal, raw upload, fresh verification, protected history, reader drainage and authorized retirement within 30 minutes while B persists new writes. The collector and retirement remained OFF throughout this probe. The preceding pp.14 failed attempt remains recorded.

[Exact page, timings and release evidence](evidence/pp15-structured-page-2026-11-19.json)

## November 18, 2026 — PP transaction-budget pipeline candidate (source only)

- pp.14 failed its first real 25-row page with PostgreSQL SQLSTATE `25P04`
  (`transaction_timeout`); the `idle in transaction` command tag does not make
  this an idle-session timeout. No cloud receipts committed and no local ACKs
  advanced. The unchanged four-second request cap remains in force.
- Candidate transport batches advisory entity locks, pipelines distinct initial
  projection reads and FK-ordered writes, and pipelines authenticated projection
  readback. Repeated mutable keys advance through checked prior revisions in
  memory. Receipts/checkpoints remain one atomic transaction; exact immutable
  revision payload retention remains explicitly opt-in and its migration is not
  applied by this source change. Ambiguous-commit replay still verifies exact
  receipts, rather than treating the previous exception as proof of rollback.
- Disposable native PostgreSQL 17 qualification: nine applicable transport tests
  and thirteen envelope/connection tests passed. A generated 25-row page matching
  the real type mix (12 candles, 12 revisions of one current-price key, one
  market; 14 projection keys) passed with 100ms per round trip/pipeline boundary
  and 200ms per connection. With exact revision retention enabled, import took
  about 1.53s across 12 observable waits, followed by exact readback and recovery
  of all 25 immutable envelopes. A separate FK-dependent page imported in about
  1.10s/10 waits and read back in about 0.54s/5 waits. These are generated timings,
  not a live pooler performance claim; protocol handshakes are not individually
  counted. The supplied history-only cluster lacks local ops tables, so the
  local generation/ACK test remains for the full isolated CI environment.
- Remaining gates: exact-source full CI, newly qualified candidate, bounded real
  page import/readback/local ACK evidence, then sustained verified-and-ACKed
  throughput exceeding the observed arrival rate. A page PASS alone establishes
  neither catch-up capacity nor continuous archive operation. No cloud retry,
  host deployment, live retirement, or production action is authorized by this
  entry; live retirement remains disabled.

# BTC Intelligence Rebuild Plan

## November 19 — PP revision authority and exact retirement source

At 05:38:37 UTC the reviewed additive Supabase migration
`20261119020000_pp_structured_revision_payloads.sql` was applied, SHA-256
`a29766873eb0ffe8c7e33522931ae0c6eb1a41dbb7dffc96122b4403c1b98d92`.
The new table had zero envelopes, two PP-origin RLS policies and a PP login
with SELECT/INSERT only. No ordinary anonymous, authenticated or service-role
table grants were present. All 5,268 PP receipts remained. Existing receipts
need exact local-envelope backfill and verified reconstruction.

The local PostgreSQL migration `0003_pp_retirement_authority.sql` adds an
owner-issued ticket for one PP A or B generation. Local migration, issuance,
deployment and actual retirement are separate. The proposed operator sequence:

1. Verify the exact released image, restricted history-reader identity,
   recovery of the reviewed archive through that reader, protected references,
   fresh seal, active collector and its opposite slot. Check the local inventory
   fits the deadlines. Record the reader evidence SHA-256.
2. An authorized operator must establish a change freeze covering **all**
   privileged Supabase policy/object/database mutations through local commit,
   record its scope, responsible privileged actors, expiry and SHA-256, and
   explicitly accept the trust boundary. This is a procedural control for
   trusted administrators; a service key or project owner can bypass ordinary
   Storage RLS. Hold if an actor or path is uncovered or a policy change is due.
3. With the PP migration role, use `deploy/preprod/issue_pp_retirement.sql` via
   `psql -X -qAt -v sealed=... -v collecting=... -v seal_hash=... -v row_count=...
   -v release_sha=... -v policy_epoch_hash=... -v history_reader_proof=...
   -v freeze_started_at=... -v freeze_ends_at=... -f ...`.
   Send its sole result directly into a private, mode-0400, one-shot file.
   Bind that file at `/run/secrets/pp_retirement_ticket` only in the exact
   release's supervised one-shot container. Supply explicit ISO timestamps with timezone for the attested freeze, at most 295 seconds long. The ticket expires at the earliest of the attested end and the standard two-minute limit. The two-market profile uses the earliest of the attested end, issuance plus 295 seconds, and the original seal plus 30 minutes. Missing, expired or future freezes yield no ticket.
4. With the existing PP verification flags and exact four target arguments,
   enable `TRADEBOT_PP_EXACT_RETIREMENT=true`, bind the verified release and
   evidence digests via `TRADEBOT_PP_VERIFIED_SOURCE`,
   `TRADEBOT_PP_POLICY_EPOCH_SHA256`, and
   `TRADEBOT_PP_HISTORY_READER_PROOF_SHA256`, and pass
   `--retire-with-pp-permit` to `python -m postgres.pp_retirement_verify`.
   No API or recurring worker exposes this operation. The generation and
   manifests stay locked locally through complete fresh reads, new opposite-slot
   commits, a final reference/reader check, a 5 ms DDL lock wait and commit.
   The transaction consumes the ticket, records retirement and drops the exact
   registered child. An exception before commit rolls all three changes back.
5. After any ambiguous process/connection result, check the exact child,
   generation state and ticket consumption from the migration identity before
   considering any retry. Revoke an unused ticket via its exact ID on failure,
   remove the one-shot mount, release the change freeze, then verify API history,
   predictions, active B persistence and available disk against the same target.

No live permit or local DROP has been issued. The 30-minute seal-to-removal
target still requires actual PP evidence. Production remains outside this route.

## November 19 — bounded two-market final verification profile

Default PP and production archive/readback limits remain in force for ordinary
cycles. The PP operator can select `--two-market-window` with
`TRADEBOT_PP_TWO_MARKET_READBACK=true` for one reviewed seal and its actual
B successor. This mode uses 192 budgeted calls, 128 MiB cumulative compressed
raw and decoded structured envelopes, 500 rows per page, 2 MiB per raw object,
4 MiB per decoded page, four seconds per remote operation and **240 seconds
maximum final work**. The earlier of the work deadline and the persisted
database seal time plus 30 minutes stops work. Startup alignment, archive
delays and time already spent in B cannot reset the seal clock. Local manifest
and generation locks, complete authenticated readback, evidence, reader
drainage and B persistence checks still apply. Generic limits remain 24
calls/16 MiB/20 seconds. Full PP runtime and cloud timing are outstanding.

Sizing includes the original 4,845 raw and 5,268 structured records plus up to
45 minutes of A (startup alignment plus two complete markets). The measured
804 raw rows/minute and 13.25 structured rows/second project to 41,025 raw
and 41,043 structured, about 83 objects and 83 structured pages at 500 per
call plus machine authentication. Read-only measurement on PP found
8,309,661 canonical bytes across all 5,268 structured records and 11 pages.
The largest 500-row page was 842,854 bytes (about 1,577 bytes/row overall). A linear extrapolation gives
roughly 65 MB structured plus 5.25 MB compressed raw before newer projection
envelopes or a larger workload. Every actual sealed generation still requires
its own local inventory. These bounds cover a qualification attempt, not a
production sizing claim. The earlier ten-object synthetic transfer measured
14.564 seconds for upload plus two verified reads; this does not measure
full-window cloud, database or filesystem performance.

The generated native PostgreSQL 17 peak scenario prepared and re-read 41,025
raw rows and 41,043 structured records using the isolated in-memory archive.
It charged 166 read calls and 65,689,621 bytes while B committed 83 writes on
separate database connections. Preparation, archival, inventory and fresh
readback together took 36.39 seconds locally. An expired 30-minute window
issued zero further cloud calls and retained A. The generated fixture omits
real network delays and uses synthetic structured revisions. No PP drop or
budget change was applied by this work.

Run inventory first. After the exact scope passes, a qualified operator may
pass `-v window_profile=two_markets` to the existing ticket issuer. This
ticket lasts at most 295 seconds within the existing five-minute SQL maximum
and expires by the seal deadline. Standard issuance remains two minutes.
Inventory never issues a ticket. If commit acknowledgment arrives after the
deadline, record the confirmed committed result as late and fail the timing
criterion. Keep A on any precommit failure.

## Current PP checkpoint — November 18, 2026

### pp.14 deployment and real structured history result — November 19 UTC

PP deployed **v0.2.0-pp.14** at `1a46b80` and entered ready-off. Its collector stayed
OFF. [Exact CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44437167348) · [Publication](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44437594161) · [PP CD](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44437722926) · [Ready-off](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44438049908)

The one-use `history_v2` proof **FAILED** on real outbox IDs 7314–7338. The page
contains twelve candle identities, twelve price revisions sharing one identity and one
market. Supabase logged SQLSTATE `25P04`, FATAL, command tag `idle in transaction`
at 01:37:24.196 UTC for the restricted writer role. Session start was reported at
01:37:20 UTC with one-second precision. The log did not identify the last completed SQL
statement. The owned probe exited 1 and was removed. The local backlog remained 5,268,
local acknowledgements remained zero and independent cloud reads found zero matching
receipts both before and after. The pp.12 failure remains recorded separately.

Hold the live test while the exact structured page cannot complete inside its existing
transaction budget. Diagnose the verified page shape and sequential network round trips,
qualify a changed transaction path with exact-content and atomic-rollback checks, and
reconcile the exact identities before a reviewed successor attempt. No raw upload,
switch, retirement or production mutation occurred during this checkpoint.
[Sanitized evidence](evidence/pp14-structured-page-2026-11-19.json)

### Optional archived-history reader for PP

The API uses its existing local application login for read-only history queries. For explicit
archived-history requests it can mount four separate `history_reader_*` credential files.
The PP API remains UID 10001. Reader files are individually owned by 10001 with mode 0400
under the existing root-managed runtime-secret directory. The API receives no lifecycle,
structured database, archive-uploader, admin or service key. Ordinary dashboard and prediction
queries continue using the local data path.

Activation requires a distinct Supabase Auth UID with authenticated role and administrator-set
`tradebot_role=pp_storage_history_reader`, `tradebot_origin=pp-live-pp`. Review the private
Storage policies in `supabase/review/pp_history_reader_policies.sql.in` before applying them
for that UID and the exact existing uploader UID. Verify scoped authenticated GET, denial of
listing, wrong origin, upload, replacement, move and deletion, and uploader independence
through the real restricted HTTP identities before activation. Keep the sanitized proof.
The generated SQL fixture deliberately grants broad authenticated rights and verifies the
reader-specific restrictive policies still deny mutation, listing and off-origin read.

The exact release's PP operator can then bind the proof in root-owned mode 0400
`/etc/tradebot/pp-runtime/history_reader_authority.json` with precisely these fields:
`source_sha`, `image_id`, `scope=pp_raw_get_only`, `reader_uid`, and `policy_proof_sha256`.
The accompanying root-owned mode 0400 `history_reader_proof.json` contains exactly
`project_ref`, `bucket=market-raw`, `origin_id=pp-live-pp`, `reader_uid`,
`effective_role=authenticated`, `authenticated_get=pass` and the ordered denied operations
`wrong_origin, list, upload, replace, move, delete`. The controller checks its exact hash
and fields. Presence selects the optional API-only Compose overlay on entry to the live profile.
A missing marker leaves cloud history disabled. A stale or unsafe marker blocks the transition.
A subsequent release needs its own binding. Roll back through the existing leave-to-generated
transition and remove the marker before another unqualified activation.

The role/policy fixture and rendered profile are generated checks. Live reader provisioning,
HTTP rights, actual archived history after removal, privileged mutation fencing and
one-generation retirement retain separate gates. This profile does not enable removal.

### Archive history API integration candidate

The API can explicitly configure a bounded historical reader with
`TRADEBOT_PP_ARCHIVE_HISTORY=true` under the exact PP live origin. It admits
one historical request at a time, validates generation origin and creates a
generation-scoped Storage reader only for retired raw. Local reads use the
existing database credential in read-only transactions. Returned archive data
passes the existing checksum/identity decoder. Cloud failures return unavailable
through the actual history endpoint.

The new factory and API tests passed locally with the pinned backend requirements
(22 application/history tests, two platform skips). Runtime Storage mounts and
actual post-retirement retrieval remain qualification gates. This source slice
does not activate the option on PP. The running collector reads RAM/local
PostgreSQL independently of explicit historical requests.


The private PP deployment identity verified installed controller `86ba11c5a23b` from source `886e6ba740` for the revised structured transfer. The pp.14 application and exact-page timeout remain recorded separately. Source qualification alone leaves collection and retirement OFF. [PP controller identity run 44441240976](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44441240976)

### Recoverable structured revisions in private Supabase history

The proposed additive migration `20261119020000_pp_structured_revision_payloads.sql`
preserves the canonical UTF-8 envelope bytes for each exact
(origin, generation, outbox ID). An insert must match the envelope SHA-256 on
its existing receipt. The restricted PP role may append and read its own origin.
Rolling the live projection forward leaves earlier exact decimal strings, source
times and provenance recoverable. Generated PostgreSQL tests exercise old
receipt backfill, retries, payload corruption, limited retrieval, isolation and
forbidden mutation. A stored receipt alone still cannot reconstruct its input.

The opt-in importer writes projections, receipts and envelopes in one database
transaction. A bounded backfill needs exact locally retained envelopes and
existing matching cloud receipts; missing or conflicting evidence stops the
operation. Retrieval by IDs authenticates the connection and recomputes hashes
from returned bytes. The migration has not been applied to Supabase, runtime
capture is OFF, old receipts have not been backfilled and production is
unchanged. Measure the additional bytes before promotion. The privileged
archive-mutation gate for local removal remains independent.

### PP and production captures of the same venue event

**Implemented.** Archive, receipt and checkpoint identities include origin and
generation. If PP and production observe the same tick, both captures keep
their source and receipt timestamps, provenance and archive identities. Stored
capture identity alone does not establish overlap between the two feeds.

**Planned.** A common Supabase dataset view may count an event once when its
venue, feed and stable venue event ID identify the same event and its exact
source content agrees. Keep links to every original capture and its observation
time. Preserve both payloads and flag the conflict when the same venue identity
has different source content. Missing stable venue IDs leave overlap unresolved.
Keep environment-specific prediction IDs, calculation results and local capture
IDs independently addressable. This checkpoint adds no canonical-event schema
or cross-origin deduplication to the archive writer.

### PP retirement readback of prices that advance in B

The PP diagnostic compares every requested sealed structured envelope against
its original local record and receipt. In the same PostgreSQL read-only
repeatable-read transaction it checks the generation checkpoint, locates the
highest outbox ID per affected entity across this origin, verifies any newer
revision and its own generation checkpoint, and compares the current projection
to that authenticated revision. Missing immutable payloads, ambiguous IDs,
changed projections, deadline expiry and insufficient read budget preserve A.
The collector can continue writing B during the read. The generated PostgreSQL
17 regression fetched A's historical price after B advanced the projected
price and rejected both a corrupted projection and a missing newer envelope.

The PP operator confirmed at 02:19:42 UTC on November 19 that the cloud
revision payload table was absent. Runtime capture, migration and exact
receipt-bound backfill have separate qualification. The last measured A had
4,845 raw rows and a peak of 804 rows in a UTC minute. The recurring archive
worker handles up to 500 rows per object with 128 manifests. The final proof
currently has 24 requests, 16 MiB and 20 seconds for all raw and structured
reads combined. A two-market run at that peak would put about 28,965 rows in
A, requiring at least 58 raw reads alone. A 30-minute deadline and the ability
to retire a live A remain unqualified. The diagnostic grants no deletion
authority. The hosted privileged-mutation boundary still requires a decision.

Use the same exact-target PP diagnostic with `--inventory-only` to compute a
local preflight without contacting either cloud transport. It reports manifest
bytes, per-object limits, exact local outbox pages when feasible, minimum
request/envelope bytes and the conditional allowance for newer B revisions.
An impossible minimum returns HOLD before any request. Both the inventory and
actual readback share the existing time budget. No estimate certifies latency,
wire-protocol overhead or remote immutability. The November 19 actual A
inventory reported 4,845 raw rows packed into ten objects (620,549 compressed
bytes) and 5,268 structured records. That is at least 21 read calls at 500
records per page plus the initial PP machine authentication (22 budgeted calls). The forthcoming A seal may have different coverage. The
native CI case uses those row counts with generated values, exercises 10 B
commits during fresh A raw reads and keeps the local A relation.

### Exact sealed PP readback and local retirement

The one-shot source command `python -m postgres.pp_retirement_verify --sealed UUID
--collecting UUID --seal-hash SHA256 --count ROWS` uses the bounded, PP-only
archive probe credential mounts and requires the extra explicit
`TRADEBOT_PP_RETIREMENT_READBACK=true` opt-in. Supply reviewed identities from
the local retirement report. The command rechecks sealed local contents against
fresh authenticated object reads, pages through acknowledged structured outbox
records for exact authenticated receipt/projection comparisons, checks protected
references and readers, and requires committed rows to advance in the named
opposite slot during the same verification. Its single operation uses the
existing bounded request/byte/time policy. A changed projection, transport
timeout, request exhaustion, or missing proof keeps local data. It issues no
deletion token. Cloud execution and full-window performance are outstanding.

The isolated generated retirement exercise spans multiple structured pages,
rejects changed targets, missing later-page receipts, and real unleased SQL
readers, and rehearses failure after the physical DROP before commit. Local
partition removal and retired state commit atomically; a rolled-back DROP
preserves raw A, and durable B rows survive. The code bounds DDL lock waits
to 5 ms to avoid queuing behind an unmanaged reader during B collection.
The actual PP command retains the local generation. Privileged service keys
bypass Storage RLS, and the hosted S3 compatibility documentation excludes
immutable Object Lock. A final read immediately before local commit cannot prove
the remote object remained immutable in the intervening interval. A reviewed
enforceable mutation fence or an explicitly revised authority policy and the
supported live archive-history path are required before enabling real removal.
[Supabase Storage RLS](https://supabase.com/docs/guides/storage/security/access-control)
and [S3 compatibility](https://supabase.com/docs/guides/storage/s3/compatibility).

### Sealed PP retirement decision

After the exact A → B switch, start with the UUID of sealed A. The read-only diagnostic
`python -m postgres.pp_retirement_report <sealed-generation-uuid>` runs inside the
deployed PP lifecycle container using its existing lifecycle DSN. It binds A's stored
authenticated readback receipts to its SHA-256 catalog and checks raw row count, pending
structured history, protected outbox references, current reader leases and two separate
committed B samples. A query timeout, incomplete coverage or missing evidence reports HOLD.
An unchanged B count in the two-second sample means advancement was unobserved in that
sample. This command makes no cloud calls and grants no retirement authorization.

**Decision for live PP:** retain sealed A through this checkpoint. Before an explicit
one-generation retirement can be authorized, demonstrate fresh authenticated verification
of all exact raw objects and protected structured receipts, reconstruction through the
history API, an enforceable cloud mutation fence through local removal, and exclusive
reader drainage. Bind removal to the exact generation, manifest digest and collector's
other active slot in a single crash-safe transaction. Recheck mutable state inside it;
on lost proof or a failed check keep A. Qualify interrupted execution and post-removal
archived-history access on isolated data. The live implementation still enforces
generated-only retirement. Release/deployment of the diagnostic alone never changes it.

`preprod` source `2e38ecdf693fed194960fc8fd67286854decb221`
passed exact CI 44422595480 and was published as `v0.2.0-pp.12` in
run 44423143306. Manual PP CD
[44423321845](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44423321845)
**PASSED** in generated-only scope. PP application services run the exact
release; PostgreSQL and the private API/dashboard are healthy. A separate
one-use [mode transition 44423758592](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44423758592)
entered `PP_LIVE_READY_OFF`: the PP collector is **OFF**. Raw archival,
retirement, paid AI and production changes remain **OFF / not performed**.

The first exact-generation, 25-row `history_v2` structured probe consumed its
single-use authorization and **FAILED**. Supabase logged SQLSTATE `25P04`,
terminating the restricted PP session for transaction timeout about four
seconds after authentication. Read-only reconciliation found **zero** matching
`pp-live-pp` cloud receipts/projections/checkpoints and **zero** local outbox
ACKs from the selected 25 rows. The precise slow SQL operation is not yet
identified. Do not retry the unchanged probe or claim cloud sync PASS. Improve
round-trip efficiency and sanitized phase diagnostics, then qualify an exact
successor before a separately bounded cloud attempt.

The one-use permit protects this first probe; it is **not** the intended
continuous sync policy. A default-OFF finite drain exists in source, but has
no deployed schedule or service route. The last observed `pp-live-pp` pending
backlog was 5,268 rows. The previous bounded live session added about 13.3
rows/second, so sustained ACK throughput and outage runway must be measured
before another long live run. Separately, the PP release inventory currently
counts **all** outbox rows per origin against 10,000, including ACKed rows;
ACK does not free that lifetime release bound. Any bounded-ledger solution
must preserve verified evidence for protected references and release recovery.

PR #131 prepares a default-off, root-controlled recurring service for the second checkpoint.
It selects sealed generations first, sends a page at a time, acknowledges
after authenticated readback and backs off after a cloud outage. The root installer starts, stops and inspects the exact worker using the
reviewed probe network and mounts. A durable owner record fences CD and mode
transitions until the operator proves the worker stopped. Release, host
installation and sustained throughput qualification are pending.

### November 19 UTC — synthetic Storage transfer scope before live rotation

The measured active PP generation packed to 10 chunks totaling 620,549 bytes. The prior PP Storage proof contains a single 126-byte object. The reviewed raw worker requires a sealed generation. Prepare an independent PP transport measurement with 10 clearly synthetic gzip objects matching all measured chunk sizes, using the deployed restricted PP writer and the existing PP network. The operator script’s default prints the exact scope offline.

The single execution may perform up to **31 requests in 60 seconds**, with four-second request deadlines. This includes machine authentication, 10 create-only uploads, 10 immediate authenticated reads and 10 final authenticated reads. Expected body transfer is 620,549 bytes up and 1,241,098 bytes down. Existing keys, unexpected HTTP responses, oversized or different bytes, deadline expiry and additional calls stop the operation. Partial uploads stay retained for reconciliation. The operator must bind the exact tested script, PP host/image, four existing Storage credential files, empty synthetic namespace and confirmed collector-OFF state. No SQL credential is mounted and the probe cannot record local manifests or retire a partition. Its results qualify transport for this footprint only. The 30-minute seal-to-retirement measurement remains a separate live checkpoint.

[Reviewed keys, sizes, source hash and execution scope](evidence/pp-raw-transfer-scope-2026-11-19.json)

### November 19 UTC — qualified recurring page comparison on isolated PostgreSQL

The real PP 25-row worker cleared its backlog at 12.15 acknowledgements/s versus 13.25 arrivals/s during the latest retained live interval. The source candidate selects 50 rows for the recurring worker. The one-shot operator probe remains capped at 25. Requests remain serial with a four-second deadline each, two authenticated operations per page, 256 KiB decoded per page and the existing 100 ms unlocked handoff. Oversize pages are bounded by the existing byte-aware query.

On an isolated PostgreSQL 17 database, generated cases covered mixed candles/price revisions, one mutable price key and distinct candle keys. The fixture added 100 ms per SQL round trip or pipeline boundary and 200 ms per remote connection. All 600 rows were verified remotely and acknowledged locally. Each case includes local page reads, authenticated readback, exact revision payload retention, local ACK and the unlocked handoff. On 25-row pages the cases sustained 10.47–10.51 rows/s. On 50-row pages they sustained 15.95–18.45 rows/s. Slowest 50-row upload was 2.463 s, authenticated readback 0.800 s and full page 3.348 s. Production pooler performance, the behavior of future page shapes and sustained overlap with a collecting B remain unqualified. PP's deployed release and its real collector stay held at the recorded baseline.

[Generated comparison and bounds](evidence/pp-structured-recurring-50-generated-2026-11-19.json)

### PP release inventory implementation

The release controller now fingerprints the complete outbox, including payloads,
ACK timestamps and protected-reference identities. It checks the 10,000 pending
rows per origin admission bound independently. For raw and core it fingerprints
all previously reviewed identity/hash columns across the full table. SHA-256
pages keep the inner aggregate small. Read-only preflight exercises the scans
before stopping services. The same evidence is compared under the writer fence
and during recovery. Server statements have a 19-second timeout within the
existing 20-second command budget. Cost still grows with history, and eventual
compaction of independently verified evidence remains a separate storage task.

Generated PostgreSQL 17 exercised 10,103 lifetime rows, including 10,100 ACKed
rows. Mutations above the old boundary changed the raw and outbox fingerprints.
A 10,003-pending fixture stopped admission and inventory. Local controller suite
ran 180 tests with four platform skips. PP runtime deployment and representative
scan timing remain open.

### Two-market PP window qualification candidate

For the explicit PP qualification overlay, A begins its **observation** at the next
complete official BTC 15-minute interval after collector enable. Its earlier
partial data remains part of the sealed raw generation and its archive. Verify
two consecutive exact market IDs and 900-second boundaries with on-time Polymarket
source/receipt evidence in A; switch on the first lifecycle tick after both end.
The operator observer independently checks continuity and freshness. B's 30-minute
observation starts at its actual atomic switch. Keep the verified A until a separate
retirement qualification passes. The normal 72-hour rotation policy still applies
outside this PP test overlay.

The exact ON permit may request up to 4,560 seconds on PP (up to 15 minutes
of alignment, two 30-minute observations and one minute for sampling). ON remains
bounded by the durable PostgreSQL lease and the supervisor. OFF survives restart.
Use controls from a reviewed PP workflow revision that accepts this duration.
For the two-market PP profile, the existing host reserve of 10 GiB free is
checked on the **PostgreSQL data filesystem** at admission and each live
lifecycle tick. The switch itself uses observed market boundaries. A low or
unavailable sample disables the writer lease durably and preserves both slots.
The controller binds the actual Docker volume and read-only mounts before ON;
each worker reads fresh kernel filesystem statistics without reading a secret.
The archived generation, receipt and occupied-slot safety rules still apply.
A historical fixture-size hold remains recorded and requires review.

### PP window qualification measurements

At 00:56:57 UTC on November 19, a pinned read-only PP sample found the
collector OFF, A at 4,845 rows and 9,109,504 bytes, database 60,430,003
bytes, 56,779,476,992 filesystem bytes free, and 1,192,636,416 bytes of
available RAM. Allocated WAL was 33,554,432 bytes. WAL written was
170,415,907 bytes since November 13 at 00:57:11 UTC (whole cluster).
Core relations occupied 14,114,816 bytes including 3,620,864 of indexes;
ops 27,787,264 including 6,569,984 of indexes; raw 9,437,184 including
2,547,712 of indexes; archive 155,648 including 114,688 of indexes.
These are current sizes. Matched live-period samples with the same WAL
stats reset are required for WAL write rate and per-schema/index growth.

An offline estimate uses the November 17 live interval (282 seconds, 3,456
new rows, 6,397,952 additional raw relation bytes and 15,859,712 additional
database bytes). Allow 2,730 seconds of A growth including startup alignment
and the switch poll and 1,860 seconds of B including sampling. The projection
is **71,047,125 bytes for A** and **42,199,258 additional bytes for B**.
Database growth over 4,560 seconds projects to 256,454,918 bytes. The
projected A has 38,303 rows and needs at least 77 of the allowed 128 manifests
at 500 rows per chunk. The actual decoded-byte bound can require more.
A faster feed, large payloads, long readers, transient WAL retention, temp
files, cumulative outbox and upload stalls must be measured during the run.

On November 18 CST the pinned PP operator verified major/minor device 66305
on the host data volume, host lifecycle bind, and their corresponding
container mounts, each reporting 56,779,345,920 free bytes where measured.
The candidate worker sampler independently read 56,779,321,344 free bytes
from the existing read-only mount. This profile has no per-relation size cap.
Observe raw/total growth, free bytes, memory, WAL, live performance and
archive progress. A tested generated relation over 32 MiB exercises the
timer with sufficient space. A low, missing or stale sample keeps PP OFF
until a fresh authorized admission and adequate free space are verified.
The sampler interval permits concurrent growth between measurements.
For recovery explicitly stop collection, verify durable OFF and return to
the qualified generated profile; retain local files and all committed rows.
Production retains its own policy. Subsequent deployment and live acceptance
are recorded separately from these source qualification measurements.

### PP execution sequence

**Resume at step 1.** Receipt batching in PR #130 passed Linux CI at
`a879bc4`. With 34 ms of injected delay per SQL call, 25 rows took 2.921 s
to write (84 calls) and 1.087 s to read back (31 calls). Each operation passed
its four-second limit. Together they yield about 6.2 rows/s before local ACK
or scheduling. At the previously observed 13.3 rows/s arrival rate, a worker
processing one page at a time needs a full 25-row cycle under 1.88 s just
to keep pace. Use actual PP timings to decide what to optimize.
[Source CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44425953701)
and [PR CI](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44425963901).

| Step | Work and pass condition | If it fails |
| --- | --- | --- |
| 1. Verify one real page | Review #130, release its exact tested successor on PP with matching controller and profile, and keep the collector OFF. Select 25 pending PP identities. Record connect, write, fresh readback and local ACK timings. Pass when those exact 25 cloud receipts, final values, generation checkpoint and local ACKs agree within the existing budgets. | Reconcile committed receipts against local ACKs first. For another timeout, capture sanitized phase, statement category, elapsed time and query count. Group independent projection reads or pipeline independent writes if network waits dominate. Inspect the specific query plan or lock wait if server time dominates. Reproduce the failed phase before another cloud attempt. |
| 2. Prove recurring sync | Run the existing bounded drain under a supervised PP lifecycle worker. Each cycle reads back committed history before marking local rows synced. Give sealed generations priority. Drain the recorded backlog, verify restart and safe retries with backoff, and measure full-cycle ACK rate, oldest pending age and outage headroom. Require measured spare throughput over observed arrivals and a shrinking backlog during catch-up. | Keep pending rows durable. Investigate the measured slow phase and repeat that test. A single successful page establishes correctness only. |
| 3. Qualify the release inventory | In parallel with step 2, fix the deployment inventory that counts synced rows toward its 10,000-row limit. Test with more than 10,000 lifetime rows, including protected and pending records. Prove release and recovery still detect missing or changed evidence. For continuous operation, qualify bounded storage for synced evidence, including exact recovery and reference checks. | Preserve original rows until their replacement evidence passes. Before starting a long trial, verify that its projected growth leaves the deployment and recovery paths usable. |
| 4. Exercise the real A/B flow | Prepare the sealed-generation archive route and exercise corruption, outage and reader-hold cases on generated data first. After a capacity decision, observe two full consecutive official 15-minute intervals in A, switch to B, and observe B for 30 minutes from the actual switch. Allow startup alignment within the exact bounded lease. While B acknowledges live writes, upload sealed A's raw objects to private Storage, download them with the runtime identity, and match checksum, count and identities to the manifest. Record B's writes during verification, dashboard generation, query latency, zero two-second API timeouts, sub-second save/heartbeat delays and feature/input ages within 30 s. Report each observed switch. | On an archive error retain A and record B's remaining runway. On a feed or rollover error retain the evidence and report the affected interval. Finish the trial with PP collection durably OFF. |
| 5. Qualify retirement | After verified archive coverage, prove protected references, archived history/replay, reader drainage and protection against archive mutation through removal. At the separate retirement gate, retire the eligible PP partition and verify safe slot reuse and actual disk/WAL usage. | Keep the partition. Production cutover, first production archive verification and retirement enablement retain their separate Phase 1.75 gates. |

PostgreSQL applies the timeout to the whole transaction. Psycopg can send
independent statements together to reduce network waits. PostgreSQL supports
retiring a partition as a unit, with locking requirements that the PP trial
must measure. These mechanisms address different stages of the plan.
[Transaction limits](https://www.postgresql.org/docs/17/runtime-config-client.html#GUC-TRANSACTION-TIMEOUT),
[Psycopg pipeline behavior](https://www.psycopg.org/psycopg3/docs/advanced/pipeline.html),
[partition maintenance](https://www.postgresql.org/docs/17/ddl-partitioning.html#DDL-PARTITIONING-MAINTENANCE).

### Measured PP raw archive capacity

Bounded read-only PP inventory on November 19 UTC found slot A collecting,
4,845 raw rows and 9,109,504 allocated partition bytes. Nonempty minutes
peaked at 804 raw rows/minute. A 30–45 minute interval at that observed peak
would add 24,120–36,180 raw rows. Treat this as a scenario and record actual
counts at switch. The existing 25-row page and 128-manifest diagnostic can
cover at most 3,200 rows including existing data. The current A already exceeds
that bound. PR #132 makes this an early hold and exercises durable two-page
resume, corrupt/failed readback, and B commits during each readback in CI.

The opt-in `postgres.pp_sealed_archive --execute` entrypoint and
`runtime.sealed-archive.compose.yaml` overlay select sealed PP generations and
resume durable manifest progress. Each cycle reads at most 500 raw rows and
4 MiB decoded, verifies the restricted Storage readback, and yields between
pages. Transient Storage failures back off up to 60 seconds. The worker waits
for structured evidence to sync first. Synthetic payloads at 4,845 and 36,180
rows passed in 10 and 73 pages respectively with an injected readback failure.
The 128-manifest limit still applies, so the 64,000-row maximum is lower for
large payloads. A bounded read-only PP inventory of the actual A rows, ordered as the archive
worker reads them, found ten 500-row-or-smaller pages, largest conservative
page size 1,720,208 bytes and largest single-row allowance 11,860 bytes. These
fit the 4 MiB decoded budget. Measure compressed sizes and throughput during
the PP run. Root operator commands `sealed-archive-start/status/stop` use a
distinct ownership record, exact image, private Storage credentials and the
staged lifecycle DSN. The archive container mounts no history login. Deploy and
mode transitions require both workers stopped. The recurring raw and structured workers
use independent origin locks, so slow Storage readback leaves the structured
worker free to ACK. The diagnostic that can perform both operations takes
both locks. Stop waits for the owned
container to exit and preserves its fence if cleanup cannot be confirmed.

For larger generations, resume from the last verified manifest using the
indexed generation and manifest sequence, fetch exactly one bounded raw page,
then atomically advance its cursor after create-only upload and authenticated
readback. Stream ordered manifest pages for final coverage validation under
a repeatable snapshot, preserving the existing seal digest format. Include
history retrieval in the pagination change. Qualify with at least the observed
4,845-row shape and a 36,180-row generated burst, independently measuring
archive throughput against B growth and available disk. Exercise page 129,
crash after upload, corrupt readback, and generation identity on restart.
The prepared live host profile marker stays in ready_off even while an
operator lease runs. Prove B's actual continued collection with advancing
persisted event IDs during A verification. Keep retirement at its separate
authorization gate.

Earlier PP releases bounded ON to 1,800 seconds. The two-market qualification
uses the explicitly authorized time budget above. Both
the application and the SQL retirement function restrict partition removal
to generated qualification data. Successful real archive readback keeps A
local. If B reaches its next switch while A occupies the other slot, collection
stops. Continuous live reuse requires separate reviewed PP retirement covering
committed structured history, raw replay, protected references, reader drainage,
remote mutation authority and recovery, plus a durable collector ownership
policy for sessions beyond 30 minutes.

## Current PP release checkpoint — November 18, 2026 CST

**PP PostgreSQL live collection and Supabase runtime sync remain OPEN.**
PRs [#124](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/124)–[#126](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/126)
merged into `preprod`; their merge-commit CI passed
[44413475851](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44413475851),
[44416354874](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44416354874), and
[44417550120](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44417550120), respectively.
The pp.11 release source was `56e4de51ecaddbe4873945629ee2c24cccb3b6a3`.
Candidate [`v0.2.0-pp.11`](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.11)
was published in [run 44418143697](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44418143697)
with artifact SHA-256 `0be732be355ee9716d518219c34015855d564f69b299fe6fffaf0b55239d4a90`.
The successor controller SHA-256
`acec846b8876df991026c0437b971d525beef398ff43afa6f7a8e01ac5b80a7d`
was installed; [identity run 44418190583](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44418190583)
passed.

Manual [PP CD 44418602445](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44418602445)
**FAILED before authority consumption**. Source extraction and read-only
preflight passed, but the deployment target profile still expected the old
controller hash `c3fac37cb56945ad74d41188b8e22013a199fe8d656b87be4f4154676d3c9479`;
the installed controller is `acec846b…`. No candidate journal was created.
The unused permit was revoked. The prior four application containers and
PostgreSQL remained healthy; the API returned HTTP 200. No PP application
rollout, collection restart, cloud sync, local retirement, or production change
occurred. GitHub's Node 20 and `ubuntu-latest` notices were warnings, not the
deployment failure. [PR #128](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/128)
subsequently fixed the exact PP controller binding and sanitized future
failure codes; it merged as `f09987c5d4c408bc61ae619bbf8e276d279fe5f4`
with [CI 44421342321](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44421342321)
PASS. [PR #129](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/129)
separately pinned Node 24 Actions and Ubuntu 24.04; it merged as
`2d0a449c9c393b50ba9ccd45e41cb4f326259b70` with
[CI 44421906498](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44421906498)
PASS. Neither merge retried pp.11
or deployed PP. A new exact candidate, controller/profile binding and manual
release remain to be qualified.

## CI runtime annotation correction — November 18, 2026

The failed PP CD run 44418602445 had a deployment-control error and separate
GitHub runner warnings: old pinned actions targeted Node.js 20, and
`ubuntu-latest` was moving from Ubuntu 24.04 to 26.04. PR #129 uses reviewed
Node.js 24 action commits and explicit `ubuntu-24.04` for hosted jobs; the
private PP runner selector remains unchanged. The action versions require
runner 2.327.1 or later, and the observed PP ephemeral runner was 2.338.2.
Local actionlint and pin regressions passed. This is CI maintenance, not the
fix for pp.11's failed controller binding, and creates no database or host
change.

### Earlier pp.10 checkpoint

Small, default-OFF source milestones [#117](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/117)–[#123](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/123)
merged into `preprod`. Their exact merge-commit CI passed: #117
[44241469067](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44241469067),
#118 [44241991946](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44241991946),
#119 [44243636850](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44243636850),
#120 [44406648903](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44406648903),
#121 [44409060049](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44409060049),
#122 [44409967915](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44409967915),
and #123 [44411764423](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44411764423).
The `preprod` tip at that checkpoint was `01c726a6ada7031c7e4681988b03caf392153e58`.
The combined PP controller SHA-256
`c3fac37cb56945ad74d41188b8e22013a199fe8d656b87be4f4154676d3c9479`
was installed and its dedicated-identity
[run 44407788335](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44407788335)
passed. This verifies controller identity, not application or cloud acceptance.

Candidate `v0.2.0-pp.10` was published in
[run 44410565795](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44410565795).
The one manual [PP CD 44411133302](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44411133302)
**FAILED** after its GitHub preflight passed. Its migrate-stage inventory
incorrectly applied a 10,000-row bound to the whole `ops.outbox`: the two
isolated origins held 12,779 rows together (7,511 generated and 5,268
`pp-live-pp`), although each origin was below its own 10,000-row bound.
Controller recovery was unproven. A subsequent bounded manual restoration
returned the four application services to the exact prior image
`sha256:8b3912fd131fec1e6987a7d8cf4242896fbe62f64472aa4600612ca6c7778566`.
Docker timestamps show the PP API stopped at 22:25:29.713719463 UTC and
restarted at 22:31:11.439103596 UTC, an approximately **341.725-second PP
API interruption**. API, dashboard and state returned HTTP 200 afterward;
PostgreSQL remained healthy, and the collector is OFF. No production service
was interrupted. The per-origin inventory correction later merged in #125,
but is **not deployed**. The failed release remains failed despite manual recovery.

PR #122 prepared a fail-closed PP Storage Auth installer; #123 corrected its
publishable-key newline check after the first credential installation stopped
before writing any destination files. Neither merge enables cloud sync. No
PP structured `history_v2` runtime write/readback, sealed-generation raw
archive, local retirement, paid AI, or production PostgreSQL cutover has passed.
The five gates in the next section remain the execution order; dated sections
below preserve earlier evidence.

## PP live convergence checkpoint — November 17 CST / November 18 UTC

**Current result: PP live and Supabase runtime sync are not yet accepted.**
The PP PostgreSQL application and dashboard run. Two bounded live sessions
persisted actual feed data but failed before market-boundary/rotation
acceptance; PP was restored to generated mode with its collector OFF. The
private `history_v2` schema, exact PP grants and restricted login passed
catalog and rolled-back connection checks, but the runtime importer has not
written structured PP rows. A 126-byte private Storage object passed synthetic
upload and authenticated readback; no sealed PP generation has been archived.
PR #115 corrected the PP one-shot credential mount and merged as `6d9fe3e`;
exact merge [CI 44239876261](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44239876261)
passed. That controller and image are still **not installed on PP**.

The last live trial increased pending `pp-live-pp` outbox rows from 1,530 to
5,268 in 282 seconds, about 13.3 net rows/second. With the unchanged 10,000
row cap, the recorded 4,732-row headroom would last roughly six minutes at
that rate. This is a planning estimate, not a qualified future rate. The
25-row/20-second one-shot probe proves only a bounded cloud path; it cannot
support a 20–30 minute live run or clear the backlog by itself. Do not raise
the cap merely to make a trial last longer.

Follow the [current PP execution sequence](#pp-execution-sequence) at the top of this roadmap. The measurements above are its historical baseline.

No paid AI, trading, production deployment, PP retirement or automatic cloud
sync follows from passing an earlier gate. Record one result per gate; a
failed gate keeps its specific next action rather than rerunning an unchanged
trial. Older sections below are dated evidence where they describe superseded
cross-VM collector fencing or a completed candidate as still pending.

## CP6 exact PP structured-origin binding candidate — November 17 CST / November 18 UTC

The next default-OFF code slice narrows the active and sealed structured
workers and private PostgreSQL transport to exactly `pp-live-pp`. The previous
`pp-live-*` constructor rule could admit a wrong PP origin despite the live
`history_v2` policies allowing only `pp-live-pp`. Generated PostgreSQL tests
substitute unique isolated origins in their test process; runtime constructors
retain the exact origin.

`PPHistoryConnectionFactory` reads a private mounted DSN and a separately
mounted CA. It requires the reviewed session-pooler host, project-scoped role,
database, TLS `verify-full`, one pinned Supabase Root 2021 CA certificate,
private file metadata and a bounded connect budget. It rejects extra libpq
parameters, changed bindings and insufficient time before opening a
connection; late connections are closed. Exceptions omit credentials.
The factory is not constructed by a deployed service. The current PP host
holds root-owned secret and CA files **outside** its containers. Local focused
tests passed; exact Linux CI and isolated PostgreSQL cases remain release
gates. No cloud writes, service mount, collector, retirement or production
change is authorized by this candidate. The next independently reviewed slice
must prove an actual bounded PP importer write/readback and outbox ACK while
keeping local retirement OFF.

## CP6 private structured receipt grant candidate — November 17 CST / November 18 UTC

**Historical candidate:** the later bounded operator connection check enabled
the restricted role's LOGIN and passed a rolled-back PP receipt transaction;
see the current CP6 login checkpoint below. The NOLOGIN state and proposed
steps in this section describe the earlier grant-only review.

A generated-only candidate extends the already applied `tradebot_pp_history`
NOLOGIN role with `SELECT`/`INSERT` on `history_v2.structured_receipts`
and exact `origin_id = 'pp-live-pp'` RLS policies. The migration fails if PR
#92's receipt table is absent, its columns/RLS differ, the role has a login or
unreviewed membership, or the role has table privileges on an existing
`public` relation. A read-only cloud catalog check found only the expected
inbound `postgres` ADMIN membership (`INHERIT`/`SET` false), zero accessible
public relations and no receipt table. The candidate does not set a password,
enable LOGIN, grant UPDATE/DELETE, apply cloud DDL, or enable
sync/retirement. A disposable PostgreSQL 17 test passed the PP insert/read and
wrong-origin, mutation, row-lock and public-table denials. PR #92 merged as
`ac32805` with advisory serialization and no row locks on immutable tables or
receipts. The grant qualification applies the reviewed receipt table once
before the grant migration and generated transport test.
The later operator-only connection gate must verify the exact
[Supabase session pooler endpoint](https://supabase.com/docs/guides/database/connecting-to-postgres)
and TLS certificate, set a fresh password with interactive
`psql \password tradebot_pp_history`, and enable LOGIN only after a fresh
role/grant inventory. A credential never belongs in this migration, Git,
shell arguments or logs. Failure closes the role with `NOLOGIN PASSWORD NULL`
while sync stays OFF. Credential creation, TLS/host reachability, actual cloud
readback and the 5,268/10,000 PP outbox drain remain separate gates. The
candidate is not an archive acceptance or retirement authority.

## Active CP6 execution — PP archive identity and private Storage

**Current state, November 18 UTC:** PR #100 supplied the exact-origin
`market-raw` policy template; #104 bound it to the dedicated PP Auth identity,
and #108 amended its authenticated readback operation. Both reviewed policy
transactions were applied to Supabase. A bounded synthetic create-only upload
and later reconcile-only authenticated readback **passed**; the object remains
private and retained. The renewable-token adapter merged as PR #103; complete
PP runtime archival qualification remains open. The structured `history_v2`
role is separate from Storage HTTP. Its earlier NOLOGIN state was superseded
by the bounded PP database login check below; no application service uses
that connection yet. The existing public
Supabase tables contain historical rows; private `history_v2` remains empty.
PP collection, cloud sync, retirement and paid AI were OFF at the last
observed host checkpoint; the cloud probes did not alter that host state.
Production remains unchanged.

This is one bounded sequence with independent small PRs and exact CI:

1. **Operator-only identity provisioning:** Use Supabase Auth Admin API with a
   privileged key held only in a private operator secret file. Create one
   dedicated PP project Auth identity with a generated credential, report only
   its UID and sanitized outcome, and stop on an existing/conflicting identity
   or ambiguous response. No invitation or human dashboard password is used.
2. **Renewable runtime bearer:** Replace the fixed-token-only PP Storage path
   with bounded sign-in/refresh for that identity. Keep the publishable API key
   separate; never install a service-role/admin key on PP. Expiry, revocation,
   timeout, restart and concurrent archive calls must fail closed without
   deleting raw data or exposing credentials.
3. **Exact UID binding:** Render PR #100's reviewed policy only for the
   independently verified PP UID and exact `pp-live-pp` object namespace.
   Confirm private bucket, zero unexpected policies and operation semantics.
   Apply one reviewed migration, then prove a bounded synthetic create-only
   upload, fresh authenticated readback, and denials for wrong UID, bucket,
   origin, listing, overwrite and deletion. Keep all test objects retained for
   evidence unless a separate cleanup scope is reviewed.
4. **PP integration:** Merge the qualified structured-sync/drain changes,
   add the narrowly required `history_v2` receipt grants and cloud connection
   binding, and first drain the measured 5,268/10,000 pending PP outbox without
   collector interference. Then release the exact PP artifact and observe a
   bounded live A→B seal/archive/readback cycle. Do not infer 72-hour capacity
   from a short size-trigger test. Keep local retirement OFF until its separate
   mutation-authority, reference, reader-drain and recovery gates pass.

The first three coding parts have separate evidence below; bounded synthetic
Storage readback now passes. Generated policy denials and one live public
denial do not establish every cross-identity live denial. A passing policy
fixture or synthetic object alone is not full archive acceptance. No
production deployment or Phase 2 work follows from this scope.

### PP Auth refresh-token compatibility — November 18 UTC

A bounded live Auth sign-in returned HTTP 200 with the reviewed identity and
restricted access-token claims. Two adapter compatibility gaps were found:
the opaque refresh token was **12 characters**, while PR #103 required at
least 20; and the Auth response could be gzip encoded, while the adapter
parsed raw compressed bytes as JSON. A separate bounded diagnostic with
`Accept-Encoding: identity` returned uncompressed, valid JSON. The token
value is not recorded. Either gap can prevent the adapter from accepting an
otherwise valid response; the earlier failure is **not** attributed to just
one. These are client-validation defects, not evidence of failed Storage
permission or archive verification. A narrow default-OFF successor removes
the guessed refresh-token lower bound and requests identity encoding, while
strictly bounding and decoding unexpected gzip responses. Generated
sign-in/rotation, compression and failure regressions are the next gate;
fresh authenticated Storage readback and local-retirement HOLD remain
unchanged. No production change follows from this correction.

### PP raw Storage first live probe and readback amendment — November 18 UTC

The first private `market-raw` policy migration is recorded as ledger
`20261118031950` (`pp_market_raw_storage_auth_20261118`), rendered SQL SHA-256
`560e472b8997092961beaaca93c0a2fcb1af36bca853c59c24e8a651f19f3ac5`.
It binds dedicated Auth UID `600b06fc-f121-4a96-a21c-6278b0f38be6` and
the exact `pp-live-pp` origin. Live inventory found two policies, zero mutation
grants and a private bucket. One create-only probe POST returned HTTP 200 and
left a 126-byte synthetic object. Its authenticated GET returned HTTP 400
`NoSuchKey`; remote bytes were **NOT VERIFIED at that first attempt**. Read-only
Storage logs recorded `storage.object.upload` for POST and legacy
`object.get_authenticated_info` for GET, while the installed readback policy
permits only `storage.object.get_authenticated`. The exact object row, UID,
bucket and PP prefix matched. This supports a narrow operation-name amendment;
it does not establish a successful readback.

The successor candidate extends only the authenticated readback policy to
those two operation names. It requires a fresh SHA-256 of the existing two
catalog policies, exact UID/metadata, private bucket and the retained object
before one transactional `ALTER POLICY`. A reconcile-only probe reconstructs
the same key, 126 bytes and SHA-256 locally, then performs authenticated GET
and public-denial GET with **zero POST**. The candidate has generated tests;
at that candidate checkpoint no live policy amendment or second probe had run.
Local retirement remained OFF; PP collection and production were unchanged by
the candidate. See
[readback amendment review](PP_STORAGE_LEGACY_READBACK_REVIEW_2026-11-17.md).

**Bounded PP Storage readback PASS (November 18 UTC):** PR
[#108](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/108) merged as
`83f6a41` after exact-source [push CI 44232805427](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44232805427)
and [PR CI 44232810997](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44232810997)
passed. The catalog-bound patch SHA-256 was
`2527e7642139bb8a04d50a50baf34b1cc5a4cfd261596e380330ddd5283b1d22`;
it was applied as migration `pp_market_raw_legacy_readback_20261118`, ledger
`20261118035125`. Post-checks found the same two exact-UID upload/read
policies and zero mutation grants. A reconcile-only probe of the retained
126-byte synthetic object used **three HTTP attempts, zero POST**, matched
SHA-256 `5589f047e23adedca048ccadb7351f5d6eefb82b55314fdb3676d4a01096b7bf`
and both records, denied public retrieval, and retained the object. Storage
logs showed authenticated legacy info and authenticated object GET returning
200, while anonymous legacy info returned 400. The ephemeral bearer was
removed. This clears only the **bounded synthetic private Storage readback**
gate. Structured `history_v2` write/readback, full sealed-generation archival,
privileged mutation protection, local retirement and production remain OPEN;
retirement is OFF. See [readback outcome](PP_STORAGE_LEGACY_READBACK_REVIEW_2026-11-17.md).

### CP6 private structured receipt foundation — November 18 UTC

Default-OFF code [PR #92](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/92)
merged into `preprod` as `ac32805`; the scoped receipt-grant
[PR #106](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/106) merged
as `ddc5d29`; sealed-generation runtime-safety
[PR #97](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/97) merged as
`0efb3dc`. The reviewed additive migrations
`structured_receipts_v2_20261118` and
`pp_structured_receipt_grants_20261118` were applied through the Supabase
connector. Post-check: private `history_v2.structured_receipts` exists with
**zero rows**; `tradebot_pp_history` had **NOLOGIN** at this grant-only
checkpoint and had only SELECT/INSERT on that table. Exactly one `pp-live-pp`
SELECT policy and one INSERT policy exist; UPDATE/DELETE grants are absent, and
anon/authenticated/service-role SELECT is denied. This is a permission
foundation, **not** cloud runtime structured write/readback,
outbox acknowledgement or sustained archive result. Runtime sync, local
retirement and production remain OPEN; retirement is OFF.

### CP6 bounded PP structured-history login — November 18 UTC

After the grant-only checkpoint, the selected operator procedure enabled
`tradebot_pp_history` LOGIN with a random SCRAM credential. The exact Supabase
session-pooler endpoint and Root 2021 CA were obtained from the project
dashboard. From the existing PP VM over its pinned operator connection, the
PostgreSQL container established a TLS `verify-full` session as that role.
The root-owned PP connection file (mode 0600) and CA file (mode 0644) are
staged outside the containers; no service mount or cloud sync was enabled.

A bounded transaction read an empty `history_v2.structured_receipts`, inserted
and read one exact `pp-live-pp` receipt, rejected a wrong-origin insert, then
rolled back. Final cloud post-check confirmed **zero persisted rows**, LOGIN
enabled, SELECT/INSERT true, UPDATE/DELETE false, and exactly two receipt
policies. The temporary PP test credential file and local credential copies
were removed. Existing PP API, calculation, lifecycle, operator and PostgreSQL
containers remained running.

This proves the restricted **operator connection and transaction**, not the
application path. Runtime sync is **NO-GO** until the exact-origin constructor,
service wiring, actual importer/write/readback, and bounded backlog handling
are qualified. Archival acceptance, local retirement and production remain
OPEN; retirement and paid AI remain OFF.

**CP6 one-shot mount candidate (November 18 UTC):** A separate PP-only Compose
profile and root controller route prepare a bounded diagnostic without changing
normal generated CD or mounting cloud credentials on persistent services.
The profile is default OFF; dry-run preflight sends no cloud requests, and an
exact-page execute requires its own one-use root permit. A short-lived root
0600 copy of the PP lifecycle credential is staged in `/run` only for this
capability-free one-shot container and removed on every result path. Local
deployment controls passed 116 tests with one platform skip. The controller is **not
installed**, the new image is **not deployed**, and no probe ran. Exact Linux
CI, reviewed PP controller replacement, dry-run host preflight and separately
bounded cloud execution remain gates. [Mount review](CP6_PP_STRUCTURED_ONE_SHOT_MOUNT_REVIEW_2026-11-18.md).

## Current CP6 cloud-permission checkpoint — November 17 CST / November 18 UTC

The following role checkpoint predates the receipt migrations above; its
draft/unmerged references are historical and superseded by the current CP6
foundation result.
Scoped PP private-history role [PR #98](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/98)
merged to `preprod` as `2c6ffd2`; exact source `6d44201` passed
[push CI 44221712030](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44221712030)
and [PR CI 44221718737](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44221718737).
The reviewed SQL was applied to the connected Supabase project as migration
`20261118021900` (`pp_history_v2_role_20261118`). Readback verified a
NOLOGIN/NOINHERIT/NOBYPASSRLS role, 21 exact `pp-live-pp` policies, nine
SELECT/INSERT tables and three UPDATE tables. DELETE, `coverage`, and
anon/authenticated/service-role schema access remain denied. The existing
private `history_v2` tables still contain zero rows. This is a permission
foundation, **not** runtime enablement: no PP cloud login, Storage identity,
structured receipt grant, host credential, live cloud write or retirement
was enabled. See [the reviewed scope and remaining gates](CP6_PP_HISTORY_ROLE_REVIEW_2026-11-17.md).

CP7 code-only PRs #93, #95 and #96 have merged into `preprod` after exact CI;
the bounded Coinbase reconnect and generated-profile leave changes are **not
deployed** to PP. The last observed PP collector state remains generated/OFF
after the failed diagnostic live trial; its 5,268/10,000 pending outbox is a
separate long-session gate. CP6 PR #92 merged code-only as `ac32805`; its
default-OFF active structured sync remains runtime NO-GO. PR #97's sealed
generation drainage remains unmerged. Live A→B rotation, raw Storage
archival/readback, and local
retirement remain unproven. Production remains unchanged; I7 and Phase 1.75
remain OPEN.

## PP leave readiness candidate — November 17 CST / November 18 UTC

After the pp.9 diagnostic trial, first leave-to-generated failed with a generic
entrypoint code after service recreation; later generated API/operator checks
and one bounded permit-free recovery leave passed. The exact failed subcheck
is unknown. A small offline candidate now waits only for transient API/operator
loopback unavailability within the original 180-second leave budget, reports
fixed post-recreation failure stages, and leaves durable OFF plus the `leaving`
journal fail-closed. Generated regressions pass locally; Linux CI and any PP
controller release remain separate. See the
[leave review](PP_LEAVE_READINESS_REVIEW_2026-11-17.md). No live collection,
cloud sync, retirement or production operation follows from this candidate.

## Current CP7 result — diagnostic PP live release and trial, November 17 CST / November 18 UTC

**FAIL; PP recovered to generated mode, collector OFF.** Exact `preprod`
source `437d0a4` passed [CI 44214616202](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44214616202),
immutable candidate `v0.2.0-pp.9` passed
[publish workflow 44215401524](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44215401524),
and [manual PP CD 44216017150](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44216017150)
passed generated-mode acceptance. The bounded PP live session then stopped
after about 282 seconds with private code `coinbase_stream.unexpected`,
captured before OFF and profile restart. The exact WebSocket exception is
unknown. During 53 ON samples, API had zero errors (maximum successful latency
190.6 ms), but Coinbase input age reached 33.145 seconds near failure. Only
one market ID was seen; no boundary, A/B switch, cloud archive or retirement
was qualified. Raw A grew from 1,389 to 4,845 rows, and pending local outbox
from 1,530 to 5,268 (below the unchanged 10,000 cap).

Explicit OFF passed. The first generated-profile leave failed after service
recreation; its exact post-recreation subcheck was not logged. The existing
bounded permit-free recovery leave passed, and the journal records
`generated_restored`. All application services run the exact image with zero
automatic restarts; API reports generated mode and collector OFF; PostgreSQL
was not recreated. Ten API transport errors occurred during the two profile
recreations, none during ON or the intervening OFF period. The failed first
leave and failed trial remain failures. [Full sanitized evidence and limits](PP_LIVE_DIAGNOSTIC_TRIAL_2026-11-17.md).

**Next CP7 action:** classify Coinbase WebSocket exceptions into specific
sanitized codes and fix the generated-profile readiness race offline before
any new live attempt. Keep the PP size trigger and outbox cap unchanged until
separately qualified. Production, cloud sync, retirement and paid AI remain
unchanged/OFF. I7 and Phase 1.75 remain OPEN.

## CP7 Coinbase reconnect candidate — November 17, 2026

An isolated, default-off successor to PR #93 retries only classified Coinbase
WebSocket closure, transport and timeout failures, with 1/2/4-second backoff,
three reconnects per 60 seconds and 12 reconnects per bounded session. Storage
and ownership holds, invalid data and handshake/protocol failures remain
fail-closed; no ticks are synthesized or backfilled. The 42 affected local
tests pass, including cancellation, replay and sanitized diagnostics. Exact
Linux CI and any PP release remain separate. This does **not** explain the
historical `coinbase_stream.unexpected` PP failure. Outbox headroom and
structured drain remain independent PP live-run gates. See the
[candidate scope](CP7_COINBASE_RECONNECT_CANDIDATE_2026-11-17.md).

## Legacy collector control CI correction — November 17 CST / November 18 UTC

PR #83 successor [push CI 44213027544](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44213027544)
found a separate legacy SQLite collector-control race: after a test kills a
collector, its UNIX socket path survives. A new owner could acquire the lock
before removing that stale path, making startup appear ready while a stop
request receives connection refused. The isolated correction removes the
stale socket immediately under the new owner's exclusive lock. Six focused
legacy tests pass, including a stale-path regression. [Push CI 44213423636](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44213423636)
and [PR CI 44213449046](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44213449046)
passed; PR #90 merged to `preprod`. PP deployment remains a separate gate.
This does not change PostgreSQL storage,
Supabase permissions or retirement state.

## Current CP7 result — first PP live session, November 17 CST / November 18 UTC

**FAIL; PP is restored to generated mode with its collector OFF.** The first
PP live session persisted data from 00:42:34 to 00:45:13 UTC. It committed
1,360 Coinbase and 29 Polymarket US raw events, 28 feature snapshots and 28
predictions in PP PostgreSQL. Discovery advanced from market `2633366` to
`2637773` at the 00:45 boundary, then Polymarket became missing and Coinbase
became stale. The session durably stopped 13 seconds after the boundary.
The current operator discarded the exact source exception, so the cause is
**unknown**. The 20-minute freshness/rollover observation did not complete.

An explicit OFF and generated-profile restoration passed. The live A generation
and all 1,389 raw rows remain in PP PostgreSQL. A bounded post-recovery sample
measured 43,267,763 database bytes, 2,711,552 A-relation bytes, 33,554,432
allocated WAL bytes, 56,830,771,200 free filesystem bytes and 1,202,831,360
available RAM bytes. These are one short-session measurements, not a 72-hour
capacity result. Cloud sync and retirement stayed OFF; 1,530 pending PP outbox
rows are local. The default pending-outbox cap is 10,000 rows; whether a
20-minute cloud-OFF trial fits that cap is unqualified and must be measured.
Production and paid AI were not changed. See the dated
[first-trial evidence](PP_LIVE_FIRST_TRIAL_2026-11-17.md).

The [READY_OFF workflow](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44209122389)
is **FAILED** although its host artifact recorded `PP_LIVE_READY_OFF`: the
reporter overwrote its PASS gate before returning exit code 1. [PR #85](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/85)
merged a future reporting fix; it does not retroactively pass that run. Initial OFF
also failed on the uninitialized PP live origin; explicit empty-A bootstrap
then allowed verified OFF. Source/task failure codes in [PR #88](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/88)
and clean-start OFF in [PR #89](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/89)
have passed source qualification and merged to `preprod`; neither is deployed
to PP. The original source failure remains unknown.

**Next CP7 checkpoint:** release the qualified diagnostics and clean-start OFF
controls to PP, then run one new bounded PP-only trial with outbox-cap and
resource observation. A qualified size trigger, A/B switch, Supabase
verification and local retirement are separate later gates. I7 and Phase 1.75
remain OPEN.

The intended size-triggered 30–45 minute PP A→B qualification has **not run**:
the first live session ended after 159 seconds, before any switch. A→B with
archive readback requires a qualified size trigger and cloud path. B→A slot
reuse additionally requires separately qualified retirement authorization,
which remains OFF. The production policy stays 72 hours or qualified size.

**CP7 read-only resource observer candidate (November 17):** A separate PP
host script now takes bounded read-only samples of the PP live origin's writer
generation, up to 10,001 raw records per active generation, relation/database
bytes, WAL segment allocation, free disk and available RAM. Counts at the cap
are lower bounds. Generated tests passed; PP host execution and exact CI are
separate evidence. This observer never enables collection, cloud sync or
retirement and cannot establish a qualified size trigger by itself.

## CP7 bounded PP live API observer — November 17, 2026

The local-only deploy/preprod/live_observe.py candidate samples the private
PP API through a caller-supplied loopback tunnel and cannot enable/disable
collection. It records a bounded 25-minute session at five-second cadence,
checks dashboard/history/SSE at one-minute cadence, and reports PASS, FAIL or
INCOMPLETE against API latency, feed freshness, input/feature age, distinct
calculation/prediction IDs and a real market boundary. The report excludes
prices, credentials and response bodies. Fake-HTTP and pure-result tests pass
locally; exact Linux CI and any actual PP observation remain separate gates.
See deploy/preprod/LIVE_OBSERVATION.md. Raw-row acknowledgements, disk/WAL
growth, Supabase archive/retirement and 72-hour operation require independent
evidence.

## CP7 generated market-boundary smoke candidate — November 17, 2026

An isolated candidate combines the PP supervisor, Polymarket cycle and operator
session across a simulated 15-minute boundary. Generated missing-market and
404/429/timeout/invalid faults assert independent Coinbase progress, no old
quote replay, fixed private failure codes, durable OFF and no automatic ON.
The adjacent 34 local tests passed. Exact source `448cd1f` passed
[push CI 44217282644](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44217282644)
and [PR CI 44217319889](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44217319889);
the isolated PostgreSQL logs confirm both new smoke methods ran. This does not
identify the first PP live session's lost exception or qualify live A→B.
See [bounded smoke scope](CP7_BOUNDARY_SMOKE_2026-11-17.md).

The subsequent PP diagnostic checkpoint reported `coinbase_stream.unexpected`
before the market boundary, leaving the WebSocket exception subtype unknown.
A default-OFF successor to draft PR #93 classifies pinned `websockets==15.0.1`
closure, handshake status, protocol and transport failures into fixed private
codes. Generated fake-socket tests verify durable OFF and no payload/URL text;
35 affected local tests passed. No runtime reconnect, PP release or live
continuity result follows from this candidate. Exact successor CI is pending.

## CP6 structured import preparation — November 17, 2026

An isolated, default-off preparation now pins all eight structured cloud row
shapes to the applied private `history_v2` migration and resolves the local
`snapshot_evidence` hashless-cloud-row mapping by validating its deterministic
edge hash before omission. Generated tests check exact decimal and source-time
readback, origin-aware identities, duplicate payload conflicts and monotonic
market/current-price revision classification. The existing batch import still
holds conflicting revisions. No cloud write, outbox acknowledgement, grant,
policy or retirement authorization occurred. Runtime grants remain absent;
atomic mutable revision plus checkpoint writes and privileged mutation fencing
remain separate CP6 gates. See
[preparation evidence](CP6_STRUCTURED_IMPORT_PREPARATION_2026-11-17.md).

PR #83's refreshed [exact CI 44212187026](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44212187026)
**FAILED** in generated PostgreSQL acceptance. It seeded a price before a
15-minute boundary and queried the current-market chart after rollover; the
correct empty chart tripped the fixture assertion. The structured envelope
diff does not change that query. A bounded generated-only acceptance fix
requires the new market's exact price to appear after reseeding; an empty or
wrong-price chart still fails. Successor exact CI is required before merge.

## CP6 active structured sync preparation — November 17 CST / November 18 UTC

Draft [PR #92](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/92)
prepares a default-OFF active-generation structured importer with ordered
mutable revisions, atomic per-revision cloud receipts/checkpoints, and fresh
readback before local outbox acknowledgement. Its additive private receipt
migration is **unapplied**, with no runtime grants. Source `02dad1a` passed
local 32 focused tests, exact [push CI 44216336523](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44216336523)
and [PR CI 44216373853](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44216373853),
including actual isolated PostgreSQL. PP/Supabase runtime, narrow identity,
sustained throughput and capacity remain **NOT QUALIFIED**. No cap, service or
retirement setting changed. See the dated [CP6 evidence](CP6_ACTIVE_STRUCTURED_SYNC_PREPARATION_2026-11-17.md).

Review follow-up `e302689` passed 33 local focused tests and exact
[push CI 44218348328](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44218348328)
and [PR CI 44218357150](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44218357150).
Fresh readback now requires an exact mutable projection; a newer-looking
unreceipted cloud value cannot ACK local evidence. Active B sync also holds
while any other same-origin generation has pending outbox rows, preventing
B from overtaking unsynced A. Sealed-A drainage and cross-worker ordering
remain **NO-GO for runtime**; PR #92 merged code-only as `ac32805`.

Stacked [PR #97](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/97)
implements a default-OFF sealed A structured drain while B collects. A
same-origin PostgreSQL session lock spans import, fresh readback and local ACK;
cloud import/readback and local ACK transactions use PostgreSQL 17 whole-
transaction timeouts within the cycle budget. Source `8f4d498` passed 36
local focused tests and exact
[push CI 44221644336](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44221644336)
and [PR CI 44221649679](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44221649679),
including isolated generated PostgreSQL. This **does not enable PP cloud
sync**: actual PP-only role/grants, live readback, runtime scheduling,
connection-timeout binding and sustained backlog/outage capacity still need
proof. The 10,000-row cap and retirement OFF remain unchanged. See
[CP6 drainage evidence](CP6_STRUCTURED_DRAIN_2026-11-17.md).

## CP7 PP generated release and live-controller binding — November 17, 2026

Exact `preprod` source `9dbeec6` passed push CI
[44193279239](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44193279239)
and was published as immutable candidate `v0.2.0-pp.8` by
[44193897155](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44193897155).
One-use generated-mode CD
[44194501783](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44194501783)
passed. Host readback matched the source and image, all five PP containers were
running, and the API reported `generated` with collector OFF. The temporary
private runner deregistered.

The reviewed PP live-controller zipapp was built twice byte-identically and
installed at SHA-256 `bdb11511039365990249846d1e5a521228255530db000a25181ad260f7aebee7`.
The prior controller code remains present. Dedicated forced-command identity
run [44195257281](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44195257281)
returned `IDENTITY_PASS` for that exact hash; host API readback remained
generated/OFF. The binding is recorded in
`docs/PLAN/evidence/pp-live-controller-binding-2026-11-17.json`.
At this earlier checkpoint, READY_OFF had not been entered and no PP live feed
session had run. Cloud
sync, retirement, paid AI and trading remain OFF. A separate one-use enter and
session ON authority is required for the bounded first PP collector/query trial.

At 22:49 UTC, a bounded read-only production `/health` check returned HTTP 200
but reported collector `enabled=true`, `running=false`, Coinbase and Polymarket
streams `stopped`, and storage guard `limit_reached`. This is a fresh service
status sample, not a full persistence or feature audit. No production operation
was performed. PP as an outage standby and cross-origin gap reconciliation are
**future** resilience work, not this trial's acceptance gate.

## CP7 occupied-slot fail-closed preparation — November 17, 2026

The PP-live lifecycle candidate now commits `other_slot_not_retired` and a
durable collector OFF in the same writer-row transaction. A held B generation
cannot receive new PP acknowledgements or accept a new ON lease; the lifecycle
worker exits with a held result. An isolated PostgreSQL test covers A→B
acknowledgements, occupied-slot OFF across repository restart, refused new
writes/ON, failed mock archive preserving sealed A, and partition/database/WAL
measurements. Generated-origin behavior is unchanged; cloud sync and retirement
stay OFF.
Exact PR CI [44191643671](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44191643671)
then passed all six jobs. Its isolated PostgreSQL 17 case recorded two
acknowledgements with zero gaps, 81,920 bytes allocated in each A/B partition,
70,264 WAL bytes generated and 10,950,323 database bytes. It verified durable
OFF after restart, refused a new ON lease and preserved sealed A after failed
mock archive. These are tiny fixture measurements; deployed PP remains untested.

**Numeric PP trial trigger blocked:** the generated 24-tick qualification
measured 81,920/114,688 bytes across A/B and 143,224 WAL bytes. PP's recorded
resource snapshot had 21 generated raw rows, 57.08 GB free disk, 1.32 GB
available RAM and 32 MiB WAL. These do not measure live feed cadence,
core/dedup/outbox growth, WAL amplification or source throttling over a bounded
session. No safe PP size threshold or guaranteed switch within 1,800 seconds
can be derived from them. The live Compose profile sets no size trigger; a
bounded, measured PP live baseline must precede a separate reviewed threshold
and one-switch trial. A 30-minute trial cannot prove 72-hour rotation, cloud
archive, partition retirement or sustained lifecycle acceptance.

## CP7 isolated PP live query parity candidate — November 17, 2026

An isolated PostgreSQL 17 test now uses known normalized Polymarket US
15-minute market/BBO and Coinbase ticker/candle events under a disposable PP
live origin and finite ON lease. It checks current price source ordering,
complete candle inputs, exact decimal values and provenance, BBO observation
versus last-price-sample time, feature/prediction evidence, ordered local
history and bounded chart output. The running API's hydration, health,
dashboard contract and SSE payload are checked against those committed rows,
with source-age expiry and next-market isolation asserted separately. The
PostgreSQL chart now excludes source timestamps ahead of the query clock and
uses deterministic tie ordering; history and hydration tie ordering are
explicit. This follows the SQLite dashboard's evidence and freshness meaning
without copying its SQL or unsupported ensemble fields. Exact Linux push CI
[44191706794](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44191706794)
passed all required jobs; its isolated PostgreSQL 17 application lifecycle
suite ran 99 tests with no skips, including the PP live query case. A real PP
feed session, source cadence and rollover observation remain OPEN. No PP host,
production, Supabase, trading or paid AI operation is part of this candidate.

## CP6 PP full archive-flow distinction — November 17, 2026

The user's requested functional PP proof is a bounded A→B switch followed by
sealed-A structured sync to private `history_v2`, create-only raw upload to
private Supabase Storage, exact authenticated readback, protected-reference and
reader checks, then separately authorized local partition retirement while B
continues writing. No extra 72-hour wait follows sealing. The first <=30-minute
PP live collector/query session is a **different checkpoint**: cloud sync and
retirement stay OFF, and no PP live size threshold is qualified yet. Neither A
nor B is assigned a 30-minute rotation timer.

Fresh read-only Supabase inventory found ten `history_v2` tables but no runtime
grants or policies; `market-raw` is private with no Storage object policies.
The existing Storage adapter cannot sync structured rows, and the SQL
retirement function rejects non-generated origins. A default-off origin-bound
raw/structured transport with generated HTTP and isolated PostgreSQL tests is
under qualification. Exact source `84b0488` passed
[Linux CI 44194237939](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44194237939),
including the isolated PostgreSQL 17 A→B/B-write/mock readback case with no
skip. The transport cannot authorize retirement or prove live Supabase access;
PR #79 remains draft and is excluded from the first PP collector/query
release. See the dated
[CP6 PP archive-flow review](CP6_PP_ARCHIVE_FLOW_REVIEW_2026-11-17.md) for the
minimal remaining cloud and mutation-authority gates. No cloud or PP runtime
state changed through this read-only review.
PP and production may collect concurrently into distinct databases and origins.
As a future option, PP archives may preserve evidence during production gaps,
but a later explicit
source-ID/content-hash reconciliation must retain both originals and conflicts;
no automatic PP→production history or training merge or failover is authorized.
This is not a gate for the current PP live collector trial.


## CP7 PP live host-control candidate — November 17, 2026

A candidate extends the PP forced-command controller with one-use, exact
source/artifact/controller/image authority to enter the reviewed live profile
in durable OFF state. A root-owned persistent transition journal permits
separate authenticated OFF and generated-profile restoration after the enter
permit is consumed, including when operator HTTP is unavailable. A separate
one-use session permit binds that journal and caps ON at 1–1800 seconds; the
host command reads the private token without returning it. The manual PP
workflow uses the existing pinned key, host pin and private runner, requires a
published source and successful generated PP deployment before entering, and
records sanitized results. Local PP control tests and workflow lint pass.
The host enter path has a 600-second work budget and a fresh 180-second
recovery budget; a failed entry cannot report success after restoration.
This is source preparation only: the new controller is not installed, no PP
live profile or feed session has run, and production is unchanged. Exact push
CI, installed-hash qualification, one-use host authorization and the bounded
real-market trial remain open.

## CP7 isolated size-switch qualification candidate — November 17, 2026

A generated-origin, isolated-PostgreSQL test now measures an A→B switch while
two live-shaped ticker writers run. It checks every committed acknowledgement
against raw rows, first/second partition allocation and WAL growth, the
occupied-slot hold, and the PostgreSQL-backed API's current price generation
and dashboard data binding. The fixture derives its tiny trigger from its own
partition allocation; it is **mechanism evidence, not a qualified PP capacity
threshold**. The dashboard does not separately label the active writer
generation. Cloud sync and retirement remain OFF. Exact Linux PostgreSQL CI
and any deployed PP observation are still separate gates; no PP service,
production database, or Supabase state changes in this candidate.
The first isolated CI run caught a concurrent A→B lookup race in the joined
writer/generation read. The candidate now locks the writer pointer before a
fresh generation lookup for both ingest and calculation. Exact PR CI
[44189046509](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44189046509)
passed all jobs. Its isolated PostgreSQL 17 run recorded 24 distinct
acknowledgements, zero acknowledgement gaps, six writes to A and 18 to B,
an occupied-slot hold, 81,920/114,688 byte A/B partition allocations and
143,224 WAL bytes generated during the fixture. API current price referenced
B and the dashboard consumed that state; the dashboard still has no separate
active-writer generation label. This qualifies the generated size-switch
mechanism only. A PP runtime threshold, deployed live rotation, cloud archive,
retirement and sustained acceptance remain OPEN.

## CP7 PP live observation and OFF calculation corrections — November 17, 2026

Candidate source separates a Polymarket US REST BBO's local observation time
from the `lastPriceSample.ts` timestamp, which is not a book update time. Each
successful poll is retained as a distinct raw observation, including when the
book content has not changed. The API selects and ages the most recently
received BBO; the source sample timestamp remains exact and may be missing.
The dashboard labels the REST bid/ask and its observation age accordingly.
PP live calculation commits now require a valid ON lease before and after
their transaction, so a durable OFF cannot be followed by a new calculation
acknowledgement. Generated-mode calculation remains available. Local generated
tests cover old/missing sample times, repeated polls and quote ordering. The
isolated PostgreSQL test covers BBO hydration and calculation ON→OFF; exact
Linux CI and real-market PP observation remain open. This candidate does not
activate a collector or change PP/production hosts.

## CP7 PP host mode-transition core — November 17, 2026

The candidate `LiveTransition` component validates the normalized live Compose
overlay against the exact generated profile, checks the currently running
PostgreSQL and generated services, stops/recreates only the four application
services into PP live mode, and requires both private host API/operator routes
to report the PP live origin with a durable OFF lease. It **does not** call ON.
On leave, a bounded lifecycle-role one-off stops the collector through the
writer-row lock and independently reads back OFF before restoring generated
services. The same OFF check precedes generated restoration after a failed
entry; an unproven OFF leaves the transition held. PostgreSQL, its volume,
cloud flags and retirement are never changed by this component. Local
deployment-control tests pass, including failed start and unproven-OFF paths.

This component is **not yet installed or executable on PP**. A separate trusted
root entrypoint must bind the exact CI-passed source, image, host and one-use
authority, expose bounded ON/OFF without disclosing the operator token, and
prove recovery after interruption. Only then can a reviewed generated-only
release be switched to live mode for the real-market trial. A short trial still
cannot prove archive/retirement or 72-hour rotation; those remain separate
gates.

## CP7 independent PP live OFF recovery path — November 17, 2026

The private operator API is the normal ON/OFF route, but it may be unreachable
during a container transition. The candidate adds explicit lifecycle-role
`--stop-collector` and `--collector-status` commands for the PP live origin.
They cannot run in generated/replay mode or together with bootstrap/rotation;
they use the existing file-mounted lifecycle credential, report only bounded
state fields and never enable a collector. The intended host recovery action
can use the one-off lifecycle container to prove durable OFF even when the
operator HTTP process is unavailable. Local lifecycle tests pass. This command
alone does not install a host transition, start feeds, or alter PP/production.
The opt-in operator also revokes any stored ON lease at startup and verifies
durable OFF before creating a new session. A container restart therefore cannot
inherit the previous process's live authority. Local role/runtime tests pass;
the host restart and isolated PostgreSQL checks still need exact CI and PP
qualification.

## CP7 truthful PP live dashboard and health — November 17, 2026

Before activation, review found `Settings.public()` and the dashboard label
always claimed the real collector was OFF, even when a PP live lease could be
enabled. The candidate now polls the durable PP database lease into RAM once
per second. Live mode initially reports **unavailable**, reports OFF or ON only
from that lease, and never infers process liveness from it. The live health
result degrades when the lease is OFF or unknown. `/health`, `/system/status`,
API/SSE snapshots and the dashboard label use the same state; a database read
failure returns unavailable rather than stale healthy data. Generated mode
still reports OFF. Focused local application tests pass. Exact Linux CI,
release and real-market observation remain open; PP and production are
unchanged by this source candidate.

## CP7 database-wide PP collector lease correction — November 17, 2026

Review of the live trial found that an origin-row lease alone could admit a
second `pp-live-*` origin in the same PP database. The candidate serializes
live admission with a transaction-scoped PostgreSQL advisory lock and rejects
another active PP-live lease. An isolated PostgreSQL test starts two competing
origins and requires exactly one winner, then proves the other can start only
after durable OFF. A separate test covers acknowledged writes and lease
continuity across A→B, with the occupied-slot hold preserving B writes.
These tests require isolated Linux PostgreSQL CI; the Mac run skips without
test DSNs. No PP runtime, cloud, retirement or production state changed.

## CP7 PP live profile preparation — November 17, 2026

PR #68 merged the opt-in operator/session source after exact CI passed. A
separate `runtime.live.compose.yaml` now describes the four existing PP
application processes reading/writing only `pp-live-pp`: API, serial
calculation, lifecycle rotation and private operator. The operator alone gets
the additional app-role DSN and live-control opt-in; collector activation still
requires its authenticated bounded ON request and a durable lease. The normal
generated-only CD profile remains unchanged and rejects this overlay.

The normalized live profile is compared field-for-field with the qualified OFF
profile. Only the reviewed origin/mode, lifecycle opt-in, and operator app-role
mount/flag may differ. The local real Docker Compose render and 65 PP control
tests passed, with one existing platform skip. This is **source qualification,
not a PP release**: no host switch controller, live API acceptance, actual feed
run, Supabase archive, partition retirement or production action has occurred.
Next qualify a separately bounded PP-only host transition and recovery path,
then observe live collection across a real market boundary with cloud sync and
retirement OFF. The selected 72-hour-or-qualified-size policy remains; no
short interval is substituted for it.

## CP7 opt-in live operator runtime source — November 17, 2026

Candidate source connects the private operator's optional ON route to the
existing PP lease and bounded read-only source supervisor. It requires explicit
`TRADEBOT_PP_LIVE_CONTROL=true`, a separate mounted app-role DSN, the existing
lifecycle role and a PP origin. Startup validates both roles and schema; the
operator requests durable OFF on shutdown. Without the opt-in and secret mount,
the deployed operator still returns 404 for ON. Generated runtime/API/session
tests pass locally. The deployed PP Compose profile and CD controller do **not**
yet permit the new mount/flag; no live PP run or archive is claimed. Exact CI,
host qualification and live observation remain open.

## CP7 private ON API seam — November 17, 2026

Candidate code adds an authenticated `/collector/on` route **only when** a
qualified session controller is injected into the separate PP operator API.
The current runtime injects none, so deployed PP continues returning 404 for
ON. The route reports request acceptance, not a durable ON claim; status reads
the database flag independently. Generated API/session tests pass locally.
Runtime source/credential binding, process recovery, exact CI, deployment and
the live market observation remain open. No production or PP service changed.

## CP7 live rotation preparation — November 17, 2026

The generated-only lifecycle worker previously rejected `pp_live`, so live
collection could not exercise the 72-hour-or-qualified-size A/B switch. The
candidate adds an explicit PP-live lifecycle mode with distinct origin and
opt-in; collector, cloud sync and retirement flags remain OFF in that worker.
Focused generated configuration tests pass. This is code preparation only:
the PP Compose service still runs generated mode, and no live process, ON
control, cloud archive or production change is included. The live session and
rolling-window observation remain unperformed.

## CP7 local session-control component — November 17, 2026

The first implementation slice adds an **unwired** one-task PP operator session
controller. Generated tests verify duplicate start rejection, bounded duration,
explicit OFF, failed-session hold and refusal to restart after unproven OFF.
It has no ON route, host process binding, live credentials or source startup.
Focused local tests pass; exact Linux CI and runtime integration remain required.
This component does not change deployed PP or production and does not qualify
live collection. Continue with the private host-bound control and tests before
the bounded PP live trial. The selected dashboard/cloud/experiment data paths
below remain unchanged.

## PP dashboard and data-mode clarification — November 17, 2026

**User-selected workflow:** PP normally previews production through a
restricted, read-only production API/SSE route. Its own collector is OFF in
preview. For a bounded PostgreSQL integration test, the operator switches PP
to `pp_live`: its own read-only feed clients write only to PP PostgreSQL and
the PP dashboard reads that PP API. After the test, the operator drains and
turns PP collection OFF, confirms OFF survives restart, and switches the
dashboard back to production preview. Production collection need not pause for
this test. Preview is not a shared database connection or Docker network.

| Data path | Selected purpose | Deployed state |
| --- | --- | --- |
| Production API → PP preview | Normal PP dashboard view of production, with source/as-of labels and unavailable state on failure | **Not implemented**; PP dashboard currently shows generated PP data |
| PP collector → `tradebot_pp` | Bounded live ingestion, PostgreSQL queries, calculations and 72-hour-or-qualified-size generation qualification | Lease/schema deployed; collector process and ON path **not implemented** |
| Separate PP experiment database | Generated/replayed subsets and schema/query experiments without contaminating PP live or production history | **Not created**; current PP has one `tradebot_pp` database with generated-origin records |
| PP → Supabase | Environment-isolated structured history and verified raw archives | `history_v2` schema exists, but PP cloud runtime grants, writes/readback and retirement are **not enabled** |

Before any PP cloud write, choose and test a PP-only identity and namespace
(separate project or strictly isolated schema/object prefix) with explicit
origin/generation keys and production-query exclusion. Never let PP-generated
or duplicate live observations enter production training/evaluation as
independent evidence. Cloud write acknowledgement is distinct from verified
archive readback; no local generation is retired until coverage, checksum,
references and retrieval pass. A failed cloud cycle retains local data and
reports backlog. The live PP trial may proceed with cloud sync and retirement
OFF, but that trial cannot claim a working 72-hour archive/retirement lifecycle.

Audit the actual production and Supabase collection intervals before making
claims about missing history. Any period with no collection has an evidence gap:
later candles or market summaries may support labeled backfill, but they cannot
recreate unobserved tick/order-book events. Preserve the gap in coverage and
exclude it from algorithms that require complete live observations. Current
production collection state is **not freshly verified by this plan update**;
the last recorded legacy state was storage-held. Do not infer active production
collection from a running API service.

## CP7 collector ownership correction — November 17, 2026

The earlier cross-VM **sole real collector** rule was overbroad. PP and
production have separate databases, credentials, origin IDs and application
processes. They may independently consume the same read-only Coinbase and
Polymarket US market feeds while writing only to their own stores. A PP live
test does **not** require stopping or changing production. This supersedes the
cross-VM fence wording in older CP7 sections below and in dated handoffs.
It does not authorize any production operation.

The enforceable ownership rule is **one active PP collector session per PP
origin/database**. Its authenticated operator control must bind the PP host,
origin, active generation, session ID and expiring database lease; start no
second PP process, acknowledge OFF after draining on stop, and remain OFF after
restart unless explicitly re-enabled. PP and production must never share a
database connection, volume, credentials, outbox or archive checkpoint.
Combined source traffic needs bounded cadence, reconnect backoff and observation
of 429/throttling or subscription rejection; a source limit failure stops the
PP trial and preserves truthful stale/unavailable state. Coinbase documents
[account-level WebSocket subscription limits](https://help.coinbase.com/en/exchange/managing-my-account/market-data-connections);
the [Polymarket US data guide](https://docs.polymarket.us/data-guide/overview)
describes read-only REST/gRPC access. Neither document proves an unlimited
two-VM allowance for the exact PP request profile. Measure it during the trial.

**Revised CP7 execution order:** (1) finish a private PP ON/OFF host process
controller using the deployed lease and existing bounded source supervisor;
qualify unauthorized/repeated ON, expiry, crash, restart, in-flight writes and
confirmed OFF. (2) Verify distinct PP-only identity and PostgreSQL destination,
source cadence and resource bounds; leave Supabase sync, retirement, paid AI
and trading OFF. (3) Run one bounded PP live session while leaving production
untouched. Require advancing Coinbase and Polymarket US 15-minute records,
correct generation/market, dashboard/API/SSE, a real market boundary, no
two-second API timeouts, save/heartbeat below one second, and input/feature
ages within 30 seconds; record rate responses and disk/WAL growth. (4) Turn PP
OFF, confirm no new acknowledgements or automatic restart, and report PASS,
FAIL or INCOMPLETE against each measure. A qualified size trigger may test a
generation switch separately; archive verification still precedes retirement.
Production PostgreSQL cutover remains a later, separately controlled gate:
**then** fence the old production writer before the new production writer starts.

Current code remains default-OFF and has no PP ON endpoint or host process
controller. The pp.7 generated-only deployment passed; a live PP run has not
occurred. CP6 cloud archival and Phase 1.75/I7 acceptance remain open.

## CP7 generated-only PP lease release — November 17, 2026

The exact `preprod` source `4eea47b` passed
[CI 44166604082](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44166604082),
was published as immutable
[`v0.2.0-pp.7`](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.7),
and passed manual [CD 44167381155](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44167381155).
The deployment artifact SHA-256 was
`4b159a18fdd2142549e80f48263d41c7de9b598a4c9080a49c62c26a4e5bb768`;
the actual PP image ID was `sha256:2144186e6df0041a45dc5c54268046825a0a729b3fd6ed7f776411e5fa5e1d12`.
The workflow reported PASS for migration, schema, data correctness, API, SSE,
operator control, recovery, collector ownership, disabled flags, freshness and
market identity. The PP host postflight found five services running, the API
healthy, no remaining one-use authority and no registered temporary runner.
[Sanitized deployment evidence](evidence/pp7-generated-lease-deployment-2026-11-17.json).

This release applies lease migration 0002 and matching application code in
**generated-only** mode. PP live collection, cloud sync, local retirement and
paid AI remain OFF. The previously published pp.6 package was not deployed:
merging the documentation checkpoint advanced the branch head before dispatch,
so its unused permit was revoked. The older pp.6 paragraph below is historical;
the pp.7 result above is the current PP runtime state. Production is unchanged.
Next: qualify the host ON/OFF path and durable cross-VM sole-collector fence
before any bounded PP live run. I7 and Phase 1.75 remain OPEN.

## CP7 PP collector lease checkpoint — November 17, 2026

PR [#60](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/60) merged
the explicit PostgreSQL collector-lease migration and default-OFF, lifecycle-only
lease enforcement into `preprod` at `e849794`. Exact source CI
[44163202311](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44163202311)
and merge CI [44163745406](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44163745406)
passed. Earlier candidate failures from stale migration-count assertions remain
failures; they were corrected before the passing source. The lease rejects
expired sessions before acknowledgement and does not expose a collector ON route.

The immutable generated-only release candidate
[`v0.2.0-pp.6`](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.6)
was published by [run 44164383015](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44164383015)
for exact source `e849794`; artifact SHA-256 is
`6888e78fb23d5b60190bf1671977d408593f7d5523b968b03c9715558d2b6352`.
Read-only PP preflight matched the installed controller hash and found no unused
one-use authority. GitHub listed **no available private runner**, so no
authorization was created and no CD was dispatched. PP still runs the previous
generated-only `v0.2.0-pp.5`; schema migration 0002 is **not applied** there.
Production and PP runtime settings were not changed by this checkpoint. Restore
the previously approved ephemeral private runner, then perform the exact manual
PP release with its one-use authority and bounded smoke checks. Cross-VM
collector fencing and a host ON/OFF controller remain prerequisites to live PP
collection; CP6 cloud archival and retirement remain OFF. I7 and Phase 1.75
remain OPEN.

## Branch archive — November 17, 2026

The repository now retains four active GitHub branches: `main`, `preprod`,
`codex/lightsail-deployment` (still required by the legacy production workflow),
and `codex/phase1-75-retention-enable` (the preserved dirty original checkout and
an existing release-summary link). Forty inactive remote branch names were
removed after their exact tips were pushed to `refs/archive/2026-11-17/` and
verified. Thirty-six inactive local branches and four clean worktrees were
removed. The original dirty checkout and its files were not changed. The
[branch archive manifest](evidence/branch-archive-2026-11-17.json) records every
tip and restoration path. Archive refs preserve history; they are not active
release branches. No production or PP service changed during this cleanup.

## Active execution plan — November 12, 2026

**Phase 1.75 / I7 remain OPEN. This is the only authoritative roadmap.**
The checkpoints below implement the selected PostgreSQL direction within Phase
1.75; they are not new product phases. README documents operation; handoff points
here. Dated reports and the older sections below preserve evidence, not current
instructions. Passing generated SQLite A/B tests does not qualify PostgreSQL.

### Current verified checkpoint

- PR #14 is merged into `main` at `cf86a19`. PR #15 aligns its reviewed
  CI/CD/docs into `preprod` at `15475f7`. PR #15 CI 43338705231 passed.
- The original dirty checkout stays on `codex/phase1-75-retention-enable` at
  `0204901`; unrelated changes and the uncommitted roadmap history are preserved.
  New foundation changes are prepared from the reviewed `main` tree, not merged
  wholesale from the superseded SQLite application branch.
- Existing PP: `tradebot-preprod-01`, us-east-2a, 2 vCPU / 2 GiB / 60 GB.
  Existing production: `tradebot-analytics-01`, same region/resources. No third
  instance. Production remains the separately deployed legacy SQLite release
  `d56b4a7` by last recorded inspection, not the application on current `main`.
- **CP0 PASS; CP1 foundation PASS within generated scope.** Source `40c2761`
  passed exact push CI [43340827516](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43340827516)
  and PR CI 43340834244. Existing PP runs Docker 29.9.3, Compose 5.7.1 and pinned
  PostgreSQL 17.12. All 32 rows persisted across recreation; four restricted-role
  checks passed. Smoke 32 KiB, cluster allocation 48,205,824 bytes, sampled memory
  18.13 MiB / 512 MiB; no published port. CI rejected injected column drift.
  [Sanitized evidence](evidence/pp-postgres-foundation-2026-11-12.json).
  CP2–4 generated source and CP5 actual PP application deployment now PASS in
  generated-only scope. See the latest CP5 result below; the failed first
  attempt remains historical evidence, not the current runtime state.
- **PP private loopback access PASS in generated-only scope.** Exact source
  `b50861d` passed [CI 43765914993](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43765914993),
  published as `v0.2.0-pp.3`, and passed [CD 43766281486](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43766281486).
  The host `127.0.0.1:8000` route and operator SSH tunnel returned HTTP 200 for
  dashboard, state, health, history and SSE. Four PP services remained running;
  live collector, retirement and paid AI stayed OFF. [Evidence](evidence/pp-loopback-acceptance-2026-11-15.json).
- Production is untouched by this milestone. No new production health/collection
  claim is inferred from GitHub CI. Last recorded collection was storage-held;
  retention and paid AI were OFF.

### Parallel implementation authorized — November 12, 2026

The user authorized CP2–5 as separate feature branches and one consolidation
branch. Base: preprod `3031554`, exact merge CI 43342088466 PASS. This changes
work ownership, not checkpoint acceptance or production authorization.

| Workstream | Feature branch | Owner / scope |
| --- | --- | --- |
| CP2 | `codex/pg-schema` | Schema agent: migrations, checksum/drift contract, exact values/references |
| CP3 | `codex/pg-application` | Application agent: PostgreSQL adapter, calculation/API/SSE/dashboard, app image |
| CP4 | `codex/pg-lifecycle` | Lifecycle agent: switch/seal, outbox/archive/readback, reader drainage, history |
| CP5 | `codex/pg-preprod-deploy` | Coordinator: runtime Compose, restricted PP deployment controls, integrated CI |
| Integration | `codex/feature-postgres-pp` | Coordinator: review, dependency integration, README/master/handoff, PR to preprod |

Workers have isolated code worktrees from the same base. Original dirty checkout
remains untouched. Shared schema/interfaces must be agreed before consumers
implement SQL; schema owns that contract. No worker may silently amend another
worker's ownership or loosen a gate. Component PRs target the integration branch;
CP2 merges before consumers, then CP3/CP4, then CP5 controls after integrated tests.
The consolidated branch targets preprod only. Successful source builds do not
qualify the host controller or authorize live feeds, Supabase DDL/writes,
production changes or retirement. A failing dependency stops its dependent
release stage, while independent offline work may continue.

Each component records tested scope and gaps; no repeated CI polling or unchanged
failed-trial reruns. Manual PP application deployment follows CP5's executable
qualified route with generated data, collector/cloud/retirement OFF. The existing
2 GiB PP VM and 64 MiB generated-data foundation allowance remain the initial
limits; record any additional bounded runtime resource proposal before use.

### CP2–5 generated source integration qualification — historical source checkpoint

Component PRs [#18](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/18)
(schema `77eb698`), [#19](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/19)
(application `cdc7e34`) and [#20](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/20)
(lifecycle `c0b2cc8`) are merged into the integration branch only. The combined
source `751f1f8` passed exact Linux CI
[43346308984](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43346308984):
16 schema and 35 application/lifecycle tests, **zero PostgreSQL skips**, plus a
built runnable container and actual generated API/SSE acceptance.

The isolated runtime committed 21 generated events, rejected conflicting replay,
preserved exact decimals, published prediction history and served two SSE
connections. Maximum sampled API request 2.995 ms; complete qualification
55.835 seconds; generated relations 1,867,776 bytes, database 10,565,299 bytes,
WAL 16,777,216 bytes. These are tiny generated measurements, not host/capacity or
live-market acceptance. [Sanitized evidence](evidence/postgres-integrated-generated-2026-11-12.json).

Earlier integrated failures remain recorded: `1aa8001`/CI43345696255 rejected
migration-role access before explicit owner activation; `92f25fd`/CI43346090808
passed database suites then failed the malformed Compose tmpfs mount. Both had
specific fixes; no gate was weakened or unchanged failed run retried.

CP4 now proves generated A/B switching, current B writes during A verification,
reader/protected-reference holds, real partition removal and archived API/history
retrieval afterward. Runtime cloud transport and retirement remain OFF. The
private `history_v2` file is a contract only, not applied Supabase DDL.

CP3 is the generated adapter/dashboard/baseline-calculation milestone, not full
production parity: live feeds, production preview, ensemble/news/evaluation and
outcome display remain explicit follow-on work. CP7 must measure capacity,
core/dedup/acknowledged-outbox growth, sole-collector ownership and real rollover.

CP5 [PR #21](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/21) owns the
required combined CI job, runtime Compose and host deployment/recovery controls.
Its source/controller qualification now passes as recorded below; actual host
bindings and manual deployment remain unperformed, so target flags remain disabled. Proposed
normal runtime caps total 1 GiB (PG512/API192/calculation192/lifecycle128 MiB),
with a separate 192 MiB explicit migration container before app startup.
Generated PP smoke evidence cannot authorize production promotion. The existing
PP foundation and production are unchanged by this source milestone. Integration
[PR #17](https://github.com/JakeMofa/Trading_Bot_Analytics/pull/17) remains draft
until its own combined exact CI and review; preprod has not yet received this stack.

### CP5 controller qualification — November 13 UTC

**Final source qualification PASS:** `deb8f0d` passed exact push CI
[43351324325](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43351324325)
and PR CI 43351333800, including the descendant-cleanup regression and required
Linux-root SSH permissions case. [Final generated evidence](evidence/postgres-controller-final-generated-2026-11-13.json).
PR #21 merged into integration at `87576fd`. All four component PRs #18–#21 are
now integrated; PR #17 is the reviewed route to preprod. Its own exact merged
source CI is still required before that merge. Actual PP helper/identity/runner
installation and the first manual generated deployment remain CP5's next steps.
No host runtime qualification flag, production configuration or cloud permission
changed as part of these merges.

Source `e402a8c` passed exact push CI
[43350188521](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43350188521)
and PR CI 43350197910. Actual controller stages, API restart, one-use rejection
and forward-preserving recovery passed in 121.842 seconds, with the Linux
permissions test executed as root. Twenty-one generated events were acknowledged;
maximum sampled API request 3.585 ms. [Evidence](evidence/postgres-controller-generated-2026-11-13.json).
This proves the tested generated scope only. Subsequent review identified a
process-group cleanup edge case when a child leader exits before its descendant;
the narrow fix and regression required successor CI before installation.

The Linux controller now exercises the actual pinned PostgreSQL runtime,
explicit migrations, API/SSE smoke, API restart and forward-preserving recovery
in disposable CI. Only CI host identity is substituted. Both deployment target
profiles remain disabled until actual operator/SSH bindings are qualified.

Earlier controller runs are preserved as failures: `9fc68c2` / 43348103458
rejected the newer `ubuntu-latest` host; `a6d35f8` / 43348320613 rejected Compose
config without its inactive migration profile; `699cf20` / 43348745820 rejected
Compose's normalized absolute secret targets. The matching Ubuntu 24.04 runner,
explicit inspection of the migration profile and strictly equivalent secret
paths address those evidenced failures. Full normalized Compose validation was
also exercised locally, not only the individual failed field.

A separate operator review found the root-owned authorized-key files were not
readable by the dedicated SSH identity. Their corrected modes retain root-only
write authority while permitting authentication; Linux effective-UID tests are
required before installation. No VM change resulted from these source fixes.
The final successor result above qualifies the generated controller code;
actual PP host bindings remain a separate requirement. [Generated PP release procedure](../../deploy/preprod/RUNTIME_REVIEW.md)
keeps installation, binding evidence and the first manual deployment separate.

### CP5 actual PP bindings qualified — November 13 UTC

PR #17 merged into preprod at `ed46314` after combined source `687861e` passed
exact push CI 43351856515 and PR CI 43352101956. All four component PRs are
consolidated. The application has **not** been deployed by that merge.

The exact CI-passed `687861e` helper source is installed on the existing PP VM;
its controller SHA-256 is
`56de886e023e65ccabe712e7c4b7022247b6983e51ee72ca983df9ad990b3296`.
The real pinned, dedicated SSH identity passed its exact binding and rejected
arbitrary commands and a wrong hash. Full read-only controller preflight passed
against the actual PP host, Compose configuration, private network, volume and
prepared secret files. This is actual host evidence, not the CI hostname fixture.

The explicit role preparation recreated only PP PostgreSQL to add its lifecycle
secret mount. The same named volume preserved all 32 exact foundation rows;
four restricted roles authenticated. Recreation plus checks took 9.032 seconds;
that is not a measured API interruption because no PP application/collector was
running. No production service or database was touched.

The preprod GitHub environment now holds the dedicated key and verified host pin.
Temporary runner 27 (`tradebot-pp-operator-20261113`) is online/idle and ephemeral,
using the verified official v2.338.2 package on the existing operator computer.
It introduces no VM or AWS resource. The PP target profile may now be enabled
through a tested configuration PR using this evidence; the production target
remains disabled. No one-use deployment authority has been issued yet.

[Sanitized binding evidence](evidence/pp-runtime-binding-2026-11-13.json).
Next: merge the bounded PP profile change, require exact preprod CI, publish a
unique PP candidate, then make the first manual generated-only CD attempt.
Application deployment, acceptance and sustained/live operation remain separate.
No Supabase write/permission, real collection, retirement or paid-AI enablement
is included. CP6–10 and I7/Phase 1.75 remain open.

### CP5 first manual attempt — failed before PP application execution

**Current CP5 status: application deployment INCOMPLETE.** PR #22 merged the
qualified PP binding into preprod `d59cd1e`; its exact CI
[43353905598](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43353905598)
passed. Candidate [v0.2.0-pp.1](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.1)
and its immutable GHCR source carrier published successfully in run 43354307493.

Manual [CD run 43354829263](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43354829263)
passed hosted preflight, then failed at `actions/setup-python` on the existing
Mac operator runner: it attempted to create `/Users/runner` without permission.
The host controller was never invoked: no PP business migration or application
start occurred. This failure is not a database or application-test failure.
The unused root authorization was revoked. Ephemeral runner 27 unregistered and
removed its credential files; no runner remains from this attempt.

Scoped fix `e4b28bb` replaces only the private deployment job's interpreter
installation with a bounded validation and invocation of the existing tested
`/opt/homebrew/bin/python3.12`. Actual command execution, 34 release controls and
actionlint passed locally. Hosted CI setup and production workflow are unchanged.
Require successor exact CI and a small PR into preprod before publishing a new
candidate and issuing fresh authority. No unchanged retry or overwrite of pp.1.
[Sanitized attempt evidence](evidence/pp-first-deployment-failure-2026-11-13.json).

Actual PP currently retains the qualified PostgreSQL foundation, dedicated SSH
controller and restricted roles. The application remains uninstalled. CP6 actual
Supabase, CP7 live/capacity, CP8 exact production candidate, CP9 approved cutover
and CP10 verified lifecycle/acceptance are still open. Production is unchanged.

### CP5 actual application deployment PASS — November 13 UTC

**Current checkpoint: CP0–5 PASS within generated foundation/application scope;
CP6 is next. Phase 1.75 / I7 remain OPEN.** PR #23 fixed only the private
runner's Python setup; source push 43355664176 and PR 43355676753 passed. Its
preprod merge `a7f7cd036fec6956891707d8240f696c0cfb0925` passed exact
[CI 43355993076](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43355993076).
The failed pp.1 attempt remains failed and preserved above.

Candidate [v0.2.0-pp.2](https://github.com/JakeMofa/Trading_Bot_Analytics/releases/tag/v0.2.0-pp.2)
published in run 43356340605. Manual
[CD 43356521535](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43356521535)
**PASS**: exact schema/migrations, generated writes/conflicts, private API,
dashboard/history/SSE, source freshness/market identity and API-restart recovery.
The runtime image is `sha256:3a77dd8eccc304d0d762c7a6be0ed4f22cc62ae72efb990a8428c375ce473a84`.
Release/registry source carriers are retained, distinct from this locally built
runnable image; exact production-image promotion remains CP8.

Independent PP postflight confirmed four running containers, zero automatic
restarts, the same `tradebot_pp_pgdata` volume, all 32 exact foundation rows,
21 generated raw events and 21 predictions. Database allocation 10,122,931 bytes,
WAL 33,554,432 bytes; sampled free filesystem 57,080,659,968 bytes and available
RAM 1,324,470,272 bytes. Docker reports 796.1 MB images, 67.84 MB volume and
258 MB build cache (overlapping image/cache accounting must not be blindly summed).
These are tiny-fixture snapshots, not representative performance/capacity proof.

The job ran for 79 seconds. No real collector was running, so real collection
interruption was zero; controlled API-restart interruption was not separately
timed. The one-use authority was consumed; temporary Mac runner 28 unregistered
and removed its credentials. The host marker now records application installed,
preventing foundation-only operations against the migrated application schema.

**Access qualification and limitation:** Docker's internal-only bridge retained
isolation but did not publish the configured host `127.0.0.1:8000` mapping.
Controller smoke proves container-local API, not that host mapping. The initial
host-local probe failed and is not relabelled PASS. The separately tested route
is the existing pinned **operator SSH tunnel to the dynamically resolved API
container IP**. Dashboard 858 ms, current state 80 ms, history 160 ms, initial SSE
received, no two-second timeout; the tunnel was terminated/reaped. Keep the
restricted deployment key non-forwarding. Re-resolve container identity/IP after
recreation. No public port, firewall or additional bridge was enabled.
[Docker internal-network reference](https://docs.docker.com/reference/cli/docker/network/create/#network-internal-mode---internal).

Generated feed ages became stale after the finite smoke stopped, and health
reported that truthfully. Live collector, Supabase sync, retirement and paid AI
remain OFF. PP is not yet production preview; PP/prod databases are not shared.
Production is untouched; its earlier recorded SQLite state is not a fresh audit.
[Sanitized deployment and host evidence](evidence/pp-application-deployment-2026-11-13.json).

**Next:** CP6 reviewed additive private `history_v2` migration/permissions and
bounded actual cloud compatibility, then CP7 sole-collector live/capacity/recovery,
CP8 exact production candidate, CP9 approved cutover, and CP10 first-generation
verification/retirement/sustained acceptance. No cloud mutation or production
cutover is authorized by this generated deployment result.

**CP6 read-only review (November 15):** The confirmed Supabase project still has
ten existing public history tables and no `history_v2` tables. The migration-list
tool errored; a catalog query counted two migrations but did not verify contents. Security
advisors identified pre-existing public RLS/no-policy notices and a callable
public security-definer function; neither was changed. A generated CI gate now
exercises the private contract, privacy and exact timestamp behavior. Cloud DDL,
grants, synthetic writes/readback and mutation protection remain OPEN. See
[CP6 review](CP6_SUPABASE_CONTRACT_REVIEW_2026-11-15.md).

**Preprod CI follow-up (November 15):** Merge commit `90d24c4` failed generated
controller smoke after the first API acceptance; downstream `CI Preprod` also
failed. No database migration or production deployment follows from that failed
run. The exact child substage was not captured. A bounded generated-market
boundary correction and sanitized phase diagnostics are under qualification;
see [failure review](PP_CI_BOUNDARY_FAILURE_2026-11-15.md). Do not treat the
earlier PR PASS as a passing preprod merge gate.

**CP6 schema-only candidate:** A named additive private migration is prepared
under `supabase/migrations/20261116050000_history_v2_private.sql` for separate
review. It grants no runtime role; CI applies that exact file to disposable
PostgreSQL and checks contract parity. Cloud application, later narrow grants,
client behavior and authenticated archive readback remain separate open gates.

**CP6 cloud schema installation (November 15 CST):** Exact source merge
`589bb97` passed [CI 43807662623](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43807662623).
The reviewed migration was applied to Supabase as
`history_v2_private_20261116` (ledger `20261116050522`). Post-checks found ten
empty private RLS tables, zero anon/authenticated/service-role access, and the
same ten public tables. No cloud records or Storage objects were written, no
application was deployed, and retirement remains OFF. The schema-only subgate
is PASS; CP6 is OPEN for narrow permissions, bounded runtime write/readback,
generation checkpoints, raw archive readback and mutation authority. See
[sanitized evidence](evidence/cp6-history-v2-schema-2026-11-16.json).

**CP6 Storage transport candidate:** A default-off, project/bucket-bound
create-only raw-object adapter now has generated HTTP tests for exact
authenticated readback, identical versus conflicting duplicate objects,
ambiguous upload failure, bounded responses, invalid keys and private credential
files. It cannot perform structured sync or authorize retirement and is not
wired into PP services. Live Storage permissions, isolated cloud write/readback
and mutation authority remain open; passing mock tests do not clear them.

**CP6 credential correction:** The default-off Storage adapter now requires a
separate project API key and bearer access token, held in separate private files.
This permits a future RLS-scoped runtime identity. A service-role key or S3
access key bypasses Storage RLS and cannot establish runtime mutation limits;
no such credential is wired into PP. A scoped authenticated identity, reviewed
Storage policies, actual deny tests and privileged-mutation fencing remain
required before any cloud-enabled runtime or retirement gate.

**CP6 PP cloud binding preflight (November 17):** A separate offline module
checks exact `preprod`/`pp_live`/`pp-live-pp`, six distinct private file paths
for the Storage publishable key, dedicated Auth machine identity, independent
structured DSN and local lifecycle DSN, and OFF sync/retirement/paid-AI flags.
It checks file metadata without reading values and always returns STOP; it
does not mount a service or start cloud I/O. The structured role is still
NOLOGIN, PR #92's receipt table migration is unapplied, PR #97's worker is
unmerged, and live Storage and direct PostgreSQL authority/network gates remain
open. PR #92's importer now uses advisory serialization without row locks on
immutable tables or receipts; narrow receipt grants are separately qualified
in PR #106 and remain unapplied. See
[binding preflight review](PP_CLOUD_BINDING_PREFLIGHT_2026-11-17.md).

**CP6 structured-import preparation:** A separate, offline envelope validator
now recognizes only the eight versioned structured datasets, binds origin and
generation, compares exact primary identities/content hashes and orders FK
parents before dependents. It rejects conflicting revisions within one batch.
This is pre-import validation only; mutable projection ordering, narrow cloud
grants, actual writes/readback and durable acknowledgement remain open.

**CP6 PP SQL role candidate (November 17):** A separate small PR prepares a
NOLOGIN, exact-`pp-live-pp` `history_v2` role migration and isolated PostgreSQL
permission/denial tests. It does not grant Storage HTTP access, include PR #92's
unapplied receipt table, apply cloud SQL, enable runtime sync or authorize raw
retirement. Receipt grants, a dedicated Storage bearer and exact operation
policies, PP network/TLS/deadline qualification, and privileged mutation
protection remain separate gates. See
[role review](CP6_PP_HISTORY_ROLE_REVIEW_2026-11-17.md).

**CP6 PP Storage policy review (November 17):** A separate non-applied SQL
template outside `supabase/migrations` proposes exact PP Auth-user, bucket,
object-path and operation policies for create-only raw upload and authenticated
GET. A generated PostgreSQL fixture exercises allowed upload/readback and
denials for other identity, origin, bucket, key, list, copy, signed upload,
move, update, delete and anon access. The dedicated Auth user UUID does not
exist in this candidate; template preflight fails while unfilled. Live Storage
HTTP, token lifecycle, privileged mutation authority and retirement remain
OPEN. See [Storage policy review](CP6_PP_STORAGE_POLICY_REVIEW_2026-11-17.md).

### Fixed architecture and policy

Each VM eventually runs an independent Compose deployment: API/collector/RAM
LiveState, calculation worker, lifecycle/history worker, and PostgreSQL on a
persistent volume. Database migrations are an explicit command, never normal
application startup. PP and production have independent credentials, volumes,
networks and environment identities with the same versioned business schema.

| PP mode | Source | Collector policy |
| --- | --- | --- |
| Production preview | Restricted authenticated production API/SSE | PP collector OFF; PP API/dashboard ON |
| Isolated development | Generated or approved replay/subset in PP PostgreSQL | Real collector OFF |
| Bounded live qualification | Official feeds writing only PP data | One leased PP collector for its own database; production untouched |

PP needs a **visible, operator-controlled mode switch**. The dashboard and API
report whether they are showing PP live collection, isolated PP test data, or
production preview, including environment, data origin, as-of time and collector
ownership. A private authenticated operator API/control path may start or stop
the PP collector only after checking the durable ownership fence and current
mode; ordinary dashboard/preview credentials are read-only. Stop must drain and
acknowledge the collector, persist OFF across restarts and verify that no PP
writer can restart automatically. A failed switch leaves the previous safe
mode and reports why it was held. The controls must prevent PP collection and
production-preview mode from running together. No public collector switch or
trading endpoint is added.

**PP mode setting and transition contract (selected design, not deployed):**

| Setting | Dashboard/API reads | PP collector | PP database use |
| --- | --- | --- | --- |
| `isolated` | PP API backed by PP PostgreSQL | OFF | Generated/replayed records, or a separately identified test subset; all labelled as test data |
| `pp_live` | PP API backed by PP PostgreSQL | ON only while PP holds its local collector lease | Official read-only feed observations and predictions are persisted in PP; no production writes |
| `production_preview` | Restricted, authenticated production API/SSE proxied to PP dashboard | OFF and fenced | PP test database remains available for later work but does not supply current production prices |

The private operator setting changes the **PP dashboard's source** and may
control the **PP collector**; it never switches a database connection to
production. It is not an arbitrary database picker. If new feature experiments
need a subset, provision a separate PP test database or an explicitly isolated
origin/schema with its own migration version and read-only source proof. Do not
silently reuse the live PP origin or copy production credentials. The displayed
mode, environment, origin and last source time must travel with every API/SSE
response so a stale PP value cannot masquerade as production.

Transitions are fail closed. `isolated → pp_live` requires the qualified real
connector, PP-only writer lease and bounded
resource preflight. `pp_live → isolated` stops intake, drains/acknowledges in
flight writes, persists collector OFF, checks processes/ownership after restart
and keeps PP history queryable. `isolated → production_preview` requires the
restricted production API route and a confirmed PP collector fence. Preview
failure reports production unavailable and does not substitute PP values.
Returning to `isolated` restores PP test views without starting collection.
The later approved production cutover independently fences the old production
writer before starting the new production writer. Mode changes and failed
attempts are recorded with actor, time, previous/new mode and local lease
result, excluding credentials.

**Implementation order and proof:** (1) private PP API/dashboard access;
(2) PostgreSQL live adapters and migrated queries on generated/replayed fixtures;
(3) persisted mode/collector controls and truthful API/SSE source labels with
transition/crash tests; (4) production writer fence and bounded PP live run;
(5) stop/fence PP collection, confirm it stays OFF across restart; (6) after
production cutover, qualify read-only production preview and isolated test
subset selection. Test each mode through the actual dashboard/API and deny an
unauthorized request, concurrent collector, stale source or failed mode change.

**2026-11-13 implementation checkpoint — stable PP API route (candidate):**
The API alone now joins a dedicated loopback bridge as well as the internal
database network. The release controller requires the configured publication,
Docker's *actual* published binding, and a successful host-side
`127.0.0.1:8000/state/current` check before and after its API restart. Database
and worker services remain internal-only. Compose v5 normalization passed the
controller policy; 60 local PP-control tests passed with one platform skip.
This is code qualification, **not a PP deployment or operator-tunnel PASS**.
Its controller bundle hash, exact CI, host installation and manual PP release
must be qualified before marking checkpoint 1 complete. The live connector,
mode switch, production fence, cloud verification and retirement are still OFF.
The first exact push CI found an intentional old-controller hash pin in the
release-control test. The candidate test now verifies that it is uninstalled,
while the target profile remains bound to the separately evidenced installed
controller; deployment cannot silently treat the candidate as qualified.
The existing profile is not updated by this source PR. Successor source CI and
the staged host-controller qualification remain separate gates.

**2026-11-13 feed-contract slice (offline candidate):** Pure translators for
Coinbase Exchange BTC-USD ticker and Polymarket US BTC 15-minute market metadata
produce origin-distinct `pp_live` PostgreSQL events. They preserve original
source time, exact price text, raw payload, market identity and reference versus
settlement provenance; malformed decimal/time/window inputs fail closed. Two
focused offline tests pass. This slice does not open feeds, write PP PostgreSQL,
adapt books/candles, or authorize live collection. Those remain checkpoint 7
work requiring integrated queries, fencing and bounded PP acceptance.

**2026-11-13 PP host attempt:** PR #26 merged as `62d2944`; exact merge CI
43548036543 passed. The candidate controller `d66518ce...` was installed
briefly on the verified PP host and returned `IDENTITY_PASS` through the root
operator route. The dedicated CD key was unavailable locally, so its required
forced-command identity check was **not completed**. The previous controller
`56de886e...` was restored with no authorization or deployment dispatch.
Four PP containers remained healthy with their prior uptime; generated-mode
application source stayed `a7f7cd0`. This does **not** close stable-loopback
acceptance, change the target profile, or qualify a manual PP release. A
sanitized outcome is in
[pp-loopback-controller-attempt-2026-11-13.json](evidence/pp-loopback-controller-attempt-2026-11-13.json).

**2026-11-15 dedicated identity check (candidate):** A separate, manually
dispatched `preprod` workflow uses only the existing private runner and PP
environment credentials to call the controller's fixed `identity-v1` command.
It requires the exact installed bundle hash and records a sanitized read-only
response. Local tests and workflow validation passed. The check has not run on
PP: the approved private runner is currently unavailable. Passing this check
is required before updating the target-profile hash or deploying the loopback
release; it does not itself qualify the runtime, change the database, or enable
live collection.

**2026-11-15 PP controller binding:** The manual identity workflow was registered
from `main` by PR #30. The official ephemeral runner was checksum-verified and
used once. After a verified PP host preflight, the reviewed controller bundle
`d66518ce...` was installed without changing the database. The dedicated-key
identity run [43765449362](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/43765449362)
returned `IDENTITY_PASS` for the exact hash, then the runner deregistered.
The running PP application remains the prior generated-only release; no deploy
authority or release has been created. The updated target binding is recorded
in [sanitized evidence](evidence/pp-loopback-controller-binding-2026-11-15.json).
Its old foundation-row count is explicitly historical because an unauthenticated
PostgreSQL read was rejected. Exact profile CI, manual release and loopback
acceptance remain separate gates.

**2026-11-15 PP loopback release outcome:** PR #31 bound the verified controller
to the PP target; exact merge CI 43765914993 passed. Manual source publication
43766161257 created `v0.2.0-pp.3` for that commit. One-use CD 43766281486
passed its migration/application, schema, data, API, SSE, recovery and disabled-
flag checks. An independent operator tunnel to the host loopback route returned
HTTP 200 for dashboard, current state, health, prediction/chart/context history
and SSE; the SSE content type was correct. Maximum observed tunnel HTTP latency
was 201.7 ms across these bounded probes. Docker events show the acceptance
API restart took 354 ms from stop to start; overall collection interruption was
not measured because no continuous probe covered the initial switchover. The
one-use authority is gone and the ephemeral runner deregistered. This closes
the **private PP access sub-checkpoint**, not CP6, live PP collection, I7 or
Phase 1.75. [Sanitized result](evidence/pp-loopback-acceptance-2026-11-15.json).

Before production takes collection ownership, stop and fence PP collection so
it cannot automatically restart; keep PP API running. A storage-guard pause is
not a writer fence. Cross-host preview uses qualified private networking or an
approved tunnel and a restricted API identity. Docker bridge networks do not
span hosts. Never share database volumes or expose PostgreSQL publicly. Preview
credentials cannot call administrative or collector controls.

**Requested PP live rehearsal, before production cutover:** The deployed PP
PostgreSQL API/dashboard currently serves generated data. Its current settings
reject live collection, and runtime cloud archival/retirement are OFF; this is
not a flag-only activation. Finish and qualify the stable private API access
route, then implement the read-only Coinbase and Polymarket US 15-minute feed
adapters against PP's PostgreSQL event contract. Adapt each necessary live
collector read/write and price/history query from the legacy SQLite application;
do not infer parity from passing generated fixtures or point PP at the legacy
database. Preserve exact source timestamps, decimals, provenance, market
identity, stale/unavailable states and the serial calculation worker.

Before enabling that connector, verify PP's own collector is OFF, its lease is
unclaimed and its database destination is PP-only. Leave production unchanged.
Run one bounded PP live window. Verify persisted feed acknowledgements,
current-price and history query results/latency, calculations, dashboard and
SSE advancement, and a real 15-minute market boundary. Measure save/heartbeat
delay, API timeouts, input/feature ages, disk/WAL growth and core/outbox use
against the existing acceptance limits. A failed feed or missing market must
display its actual state. Stop and fence PP collection at the end; verify it
cannot restart automatically while PP's dashboard/API remain available.
The PP dashboard during this rehearsal reads **PP's own PostgreSQL-backed API**;
it must show the same active market, generation and fresh values acknowledged by
the PP collector. Compare new PostgreSQL lookup results with independently
checked source events and the intended legacy SQLite semantics, including
timestamps, exact values and history ordering. Record differences rather than
assuming the two database engines return identical answers.

The A/B PostgreSQL generation switch exists in generated tests, with a
72-hour-or-qualified-size policy. The live rehearsal must verify generation
identity, acknowledgements and dashboard/query continuity across a bounded
switch when a qualified size trigger permits it. Do not wait 72 hours merely
to prove the switch. Upload, authenticated readback, protected-reference and
reader-drain gates remain required before local partition retirement; cloud
failure preserves the sealed generation. No unqualified archive deletion is
enabled by the live connector test.

After PP passes and the exact candidate is released to production, production
runs its **own** Docker services, PostgreSQL volume, API and sole collector.
Production does not read or write the PP database, and its runtime does not
depend on the PP API. In the later production-preview mode, **PP reads
restricted production API/SSE responses** to display production state with its
collector OFF; PP uses its own database for isolated test data. Qualify that
authenticated private API route separately before claiming preview works.
In preview mode PP's dashboard calls the restricted production API/SSE; it is
not a second collector and does not query the production database directly.
Show the production source label and stale/unavailable state clearly. A
production API outage cannot fall back to PP's older test prices as though they
were current production values.

Local databases are `tradebot_pp` and `tradebot_prod`:

| Schema | Contract |
| --- | --- |
| `raw` | Observations/events partitioned by unique A/B generation |
| `core` | Markets, candles, current prices, features, predictions, outcomes, protected evidence |
| `ops` | Versioned migrations, ownership, health, durable outbox/checkpoints, bounded deduplication |
| `archive` | Generation state, exact coverage, manifests, verification, retirement records |

Preserve stable origin-aware identities, exact financial decimals, original
source timestamp strings, receipt/availability times and provenance. A duplicate
identity succeeds only if its content matches. Raw retirement cannot cascade
into protected evidence/predictions. PostgreSQL timestamp precision alone must
not replace the original source timestamp representation.

**A collects → switch to B → seal A → upload and verify required A data →
preserve references/history → drain readers → retire A locally → repeat.**
Rotation occurs at 72 hours or a qualified size threshold. There is no additional
72-hour wait after sealing and no guaranteed minimum 72-hour local window when
size triggers first. PostgreSQL partition retirement reclaims that relation's
storage; measure aggregate disk/WAL/temporary/log/image usage separately. Archive
failure, uncertain coverage or evidence changes preserve local data. Normal
PostgreSQL locking/maintenance still require measured interference limits.

### Supabase, hot reads and history

Selected cloud contract: additive **private `history_v2`** structured tables,
protected evidence, coverage and origin/generation checkpoints. Preserve all
existing public tables and objects. Raw remains compressed objects in private
Supabase Storage. The cloud migration is NOT applied by foundation initialization.
Same database engine does not provide automatic sync or format compatibility.

| Query | Path |
| --- | --- |
| Current dashboard / SSE | RAM LiveState |
| Recent calculations / bounded history | Indexed local PostgreSQL |
| Older structured history | Explicit historical retrieval from Supabase |
| Exact archived evidence | Catalog → authenticated download → verification → decode/replay |
| Future AI | Bounded retrieval tools returning data plus provenance |

Remote retrieval stays off the live forecasting path. Never replace a missing
live price with an old cloud price. Distinguish stale, missing and failed
retrieval. Preserve existing API contracts where possible; add truthful
source/as-of time, environment/data mode, archive coverage and retention holds.
Redis is deferred unless a measured bottleneck supports a reconstructible cache.
It cannot replace durable persistence or archive verification.

### Delivery checkpoints and evidence

Each completed milestone has a tested commit, small PR to `preprod`, applicable
CI and one consolidated outcome. Qualified default-off pieces may merge without
waiting for every Phase 1.75 gate. `main` is the intended production release
branch; production CD is manual and requires exact main-artifact PP evidence.
The obsolete `codex/lightsail-deployment` route is not the new release path.

| CP | Work | Completion gate / current state |
| --- | --- | --- |
| 0 | Consolidate plan, align reviewed main workflows/docs to PP | PR #15 merged; no SQLite A/B bulk merge; one active plan/handoff consolidated in PR #16 |
| 1 | PP Docker/PostgreSQL/developer foundation | Official Ubuntu Docker repo; pinned `postgres:17.12-bookworm`; isolated network, persistent volume, restricted roles, secrets, health; generated persistence/recreation and README commands. **PASS generated/PP foundation; PR #16** |
| 2 | Versioned local database and `history_v2` contract | Version/checksum ledger; empty/repeat/upgrade; schema/constraint/index/grant drift; wrong-environment, decimals/timestamps/identity/reference regressions; no cloud DDL until CP6 |
| 3 | PostgreSQL app and dashboard | Adapter, indexed current-price and bounded history, calculations, actual API/SSE, independent discovery/serial calculation, runnable application image |
| 4 | A/B lifecycle and historical retrieval | Atomic switch/seal, durable structured outbox, bounded archives/readback, history after real generated partition retirement; preserve on failure |
| 5 | CD Preprod | Qualified restricted host controller/deploy identity/host pin/credentials/runner; migration/app/image CI; manual PP deploy and recovery evidence; no flag-only enablement |
| 6 | Actual Supabase compatibility | Separately reviewed additive private `history_v2` DDL/grants; bounded isolated writes/readback; exact values/conflicts/checkpoints/replay; mutation-authority qualification |
| 7 | PP live/capacity/recovery | Implement and test real 15-minute adapters, migrated PostgreSQL queries and a private authenticated PP collector on/off control with durable ownership fencing and visible data mode. Explicitly fence production; bounded sole-collector PP run across a market boundary and qualified A/B switch; compare persisted data, dashboard/API/SSE and query/feature ages and latency; measure normal/outage growth; stop/fence PP collector afterward while its API stays on. Complete legacy import/recovery gates separately. |
| 8 | Exact production candidate | Reviewed small PRs assembled on main; exact image/version tested in PP; executable cutover/recovery with measured operating limits |
| 9 | Approved production cutover | Fence old writer and PP collector; verify/import committed history/delta; start the sole PG collector on production's own database and API; bounded smoke and measured interruption; retirement initially OFF. PP preview of production is a later restricted, read-only API/SSE path. |
| 10 | Lifecycle and Phase 1.75 acceptance | Separately verify first sealed generation then enable retirement; bounded automated sustained evidence across cycles/boundaries; independent legacy retirement gate |

**CP7 write-fence preparation:** A future `pp_live` ingest now checks the
locked `ops.writer_state.collector_enabled` value before any raw write. The
existing provenance-mode check still runs before database access. Generated
tests show disabled/mismatched live input is rejected before persistence.
Operator control, cross-VM sole-collector fencing and PP live activation are
still unimplemented; this check alone does not enable collection.

**CP7 stop-path preparation:** The lifecycle role now has an idempotent
`disable_collector` transaction. It locks the same writer-state row used by
ingestion, waits for in-flight holders, then durably turns the flag OFF and
advances the writer epoch. Generated PostgreSQL CI must prove the lock handoff.
There is deliberately no enable operation or operator API yet; PP live mode
still requires cross-VM fencing and reviewed authorization.

**CP7 source-client preparation:** Default-off read-only Coinbase ticker and
official-US Polymarket 15-minute discovery clients now have generated wire
tests for exact value/provenance preservation, current-market selection,
ambiguous identity and bounded failure. These clients do not own a collector
fence, write PostgreSQL, or enable PP live mode. Actual endpoint availability,
sole-collector operation and market-boundary acceptance remain open.

**CP7 read-only wire correction (November 16):** A bounded direct US endpoint
probe found an active BTC 15-minute market and a BBO response. The market list
uses HTTP compression, so discovery now bounds decoded bytes. Translators store
raw JSON as text for the PostgreSQL `raw_payload` column, keep source decimal
strings exact, and map BBO bid/ask prices without calling them calibrated
probabilities. Its available `lastPriceSample.ts` is labeled as a sample time,
not a book-update time. One bounded live read returned market/quote data; it
did not ingest, qualify sustained freshness, or establish collector ownership.

**CP7 default-off ingestion bridge (November 16):** The official read-only
source clients now have a narrow async bridge to `Store.ingest`. It requires
`preprod`, `pp_live`, and a distinct `pp-live-` origin before invoking a source;
each Coinbase ticker is acknowledged before the next is processed. Independent
Polymarket discovery persists the selected market before requesting its
matching BBO. A missing current market is not replaced with an old identity;
durable write holds and source failures propagate. Network-free tests cover
ordering, stop boundaries, mode/origin rejection and failed acknowledgements.
This is a code-only, default-off slice: the deployed Settings still rejects
`pp_live`, no process starts this bridge, and no operator enable/ownership
control exists. Integrated PostgreSQL, market-boundary and PP live evidence
remain CP7 gates.

**CP7 generated database handoff qualification (candidate):** A focused Linux
integration case simulates the collector flag only inside the disposable CI
PostgreSQL database. It checks that the default-OFF writer rejects the bridge,
then that market, matching quote and Coinbase price are acknowledged and read
through the actual indexed application queries, and finally that the durable
OFF transaction rejects further writes. This is test-only activation; it
neither supplies production fencing nor starts a PP service. Exact-source Linux
CI is required before calling this checkpoint PASS.

**CP7 operator-control code candidate:** A separately instantiated private
FastAPI surface exposes authenticated status and durable OFF for one fixed
`pp-live-` origin. It uses the lifecycle role's existing stop transaction;
unauthenticated calls do not touch the repository, errors reveal no database
details, and it reports process liveness as unknown rather than inferring it
from the durable flag. ON, mode changes, cloud controls, docs and public API
mounting are absent. This surface is not in the PP Compose deployment, has no
runtime token/role binding, and is not a live activation route. Host-side
binding, operator identity, production fence, process drainage/restart proof
and exact CI remain required before PP collector activation.

**CP7 prepared-OFF mode candidate:** The PP application configuration accepts
`pp_live` only with a distinct `pp-live-` origin, while environment startup
still rejects `TRADEBOT_COLLECTOR_ENABLED=true`. Its public status reports the
collector OFF. Generated/replay modes reject live origins, and production
preview remains unavailable. The existing Compose profile and release
controller still require generated mode; this code cannot activate collection
or change the deployed PP mode. Exact CI and a separate reviewed mode/runtime
release remain required.

**CP7 closed-candle input candidate:** A bounded Coinbase Exchange REST read
requests only the 17 completed one-minute buckets needed by the current
calculation window. It bounds the decoded response, rejects duplicate or
inconsistent OHLC rows, keeps exact decimal text and bucket-start provenance,
and omits missing intervals rather than filling them. The ingestion bridge
acknowledges each returned candle through PostgreSQL. Coinbase's
[official contract](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles)
warns that historical intervals may be absent and should not be polled
frequently. Poll cadence, end-to-end features and PP live performance remain
unqualified; no runtime starts this client or schedules requests.

**CP7 supervised-session candidate:** A bounded coordinator runs Coinbase
streaming, Polymarket discovery/BBO and low-frequency closed-candle reads as
independent tasks. Before opening any source and at one-second intervals it
requires both a caller-supplied ownership proof and the durable PostgreSQL
collector flag. Any lost proof, source failure or session deadline cancels all
tasks and invokes a required durable-OFF callback; a failed OFF acknowledgement
is reported as a hold. No automatic retry hides stale inputs. The flag is also
rechecked by each ingest transaction. Network-free concurrent tests and a
generated Linux database readback case cover these mechanics. This code has
**no process entry point, actual host lease, service binding or ON operation**.
Host control must supply the real lifecycle-role OFF callback and verify
process exit; those bindings remain open gates.

**CP7 dedicated operator runtime candidate:** The private status/OFF API can
now be constructed as a separate process with the lifecycle PostgreSQL role
and a file-mounted bearer token. Startup rejects the wrong environment/origin,
inline credentials, unsafe secret files, enabled paid/cloud/collector flags,
wrong database role or schema drift before serving. It has no ON route and is
**not present in PP Compose or the installed deployment controller**. Generated
tests cover fail-closed startup and unauthorized requests. The next release
control review must provision the token, bind only PP host loopback, verify
resource fit and process identity, and leave collection OFF. It cannot be used
as a production fence or activation authority by itself.

**CP7 host-bound operator candidate (November 16):** A reviewed PP Compose
overlay prepares a separate 127.0.0.1:8001 status/OFF service with a
root-provisioned token and lifecycle role. The generated-only controller
checks its exact network, secrets, disabled flags, process binding and
authenticated default-OFF response. This is source qualification only; the
installed PP controller and runtime have not changed. There is no ON route,
live source coordinator or cross-VM collector fence. Real collection and
retirement remain held pending their separate gates.

**PP provisioning preflight correction (November 16/17):** After PR #52 merged
as `a11d922` with exact preprod CI 44022560772 PASS, the existing PP host was
read through its pinned SSH route. Four prior containers remained active; no
release authority or operator token existed. The reviewed explicit token
provisioner stopped before writing because its foundation preflight required
`application_installed=false`, while the correctly deployed PP marker says
`true`. The follow-up code permits that marker only for explicit runtime-role
provisioning; foundation setup retains its original guard. PP services and
database were not changed. The new operator bundle is hash-verified in
root-owned staging but not installed. Exact successor CI and host rerun remain
required before any manual PP release.

**PP operator controller binding (November 17):** PR #53 merged as `989f461`;
exact preprod CI 44024202007 passed. The explicit PP runtime preparation
created only the missing operator token with UID 10001 and mode 0400. The
hash-verified controller `416f7326...` was installed, with prior helper code
retained. Dedicated-key identity workflow 44024832718 passed for that exact
hash; its temporary runner was removed. The four prior containers remained
running, no one-use authority exists, and the operator service has not started.
The [sanitized host binding](evidence/pp-operator-controller-binding-2026-11-17.json)
supports the separate deployment-profile PR. Manual PP release and its
functional acceptance remain open; live collection stays OFF.

**PP operator release attempt (November 17):** PR #54 merged as `6ff5393`;
exact preprod CI 44025449813 and version publication 44025817543 passed.
Manual CD 44026013400 **failed** after the PP controller completed its own
generated smoke and recorded PASS. The GitHub acceptance validator still
expected the older check set and rejected the added `operator_control` check
as `controller acceptance incomplete`. The single-use authority was consumed.
Actual PP now runs API, calculation, lifecycle, operator and PostgreSQL
containers; private API `/health` returned 200, unauthenticated operator
status returned 401, and authenticated status reported the distinct PP origin
with collection OFF. This is a partial deployment outcome, not a successful
release or I7 acceptance. The narrow successor keeps the PP operator check
mandatory and retains the production check set separately. No automatic retry;
new exact CI, version and one-use authority are required for a second attempt.

**PP operator release accepted (November 17):** PR #55 corrected the
environment-specific acceptance set and merged as `e907022`. Exact preprod CI
44026918955 passed; version `v0.2.0-pp.5` published in 44027242158. The
separate manual CD 44027443677 **passed** its generated-only API, SSE, schema,
data, disabled-flag, recovery and operator-control checks. A fresh private
host read found API health 200, dashboard source `generated`, distinct
`pp-live-pp` operator status with collection OFF, five running PP services and
no remaining one-use authority. The temporary runner removed itself. The
earlier failed attempt stays failed. Actual collection interruption was not
separately measured; PP live market and archival acceptance were not run.
[Sanitized release evidence](evidence/pp-operator-release-2026-11-17.json).
Next CP7 gates are an enforceable cross-VM sole-collector fence and an
authenticated, bounded ON/OFF session control before any PP live collection.

**CP7 offline activation orchestration candidate (November 17):** A separate,
unwired session function checks ownership before and after durable enable,
runs the existing bounded supervisor, and requires durable OFF on every exit.
Generated tests cover rejected ownership, ambiguous enable, ownership loss,
source failure, cancellation and unproven OFF. This does not provide a
qualified ownership proof, a durable enable implementation, an ON API or a
host process controller. PP and production remain unchanged; live collection
is still blocked on those controls and the cross-VM fence.

**CP7 expiring PP writer lease candidate (November 17):** Explicit migration
`0002_collector_lease.sql` adds a finite session/expiry to the durable PP
writer flag. A lifecycle-role method can set a 1–1800 second lease only for a
matching collecting generation; live ingestion checks the lease and rechecks
before acknowledgement. Expired leases read as OFF, reject writes, and require
an explicit idempotent OFF transaction to clear. The private status route
reports expiry but still has no ON route or process-liveness claim. Local
generated tests pass; Linux PostgreSQL migration/integration and exact CI are
pending. This code is not deployed to PP and does not prove or replace the
production fence, host process controller, CP6 cloud gate or retirement hold.
The first exact CI on `609713f` failed because generated schema tests hardcoded
version 1 and reused migration number 2 for their synthetic upgrade. The
successor makes those expectations follow the actual migration count; that
failure remains recorded until the successor passes Linux integration.
Successor `a9fd4bb` still failed on three remaining version-1 assertions in
the generated catalog tests. Those assertions are corrected in the next
candidate; neither failed CI run qualifies this migration.
CP6 cloud permissions/readback still gate retirement. Production is unchanged.

Cutover, first sealed-generation verification and retirement enablement are
separate checkpoints. Do not assume a 72-hour seal fits inside cutover. After
new PostgreSQL acknowledgements, recovery must preserve them; restarting the old
SQLite writer blindly is prohibited. Legacy SQLite is retained until its own
archive, exact reference/retrieval and reader-drain checks pass.

### Budgets, regression matrix and acceptance

Foundation: generated smoke data ≤64 MiB, PostgreSQL container 512 MiB RAM,
128 MiB shared buffers and bounded connections. Full durability/autovacuum stay
ON. Fresh resource preflight before installation: ≥10 GiB free filesystem and
≥1 GiB available RAM. These foundation prerequisites are not a production sizing
claim. Installer work bounded to 10 minutes; database up to 6 minutes; smoke to
3 minutes. Generated CI owns only its isolated project/volume. Operator failure
preserves the PP data volume; no automatic deletion/rollback of database contents.

Required subsequent regressions:
- Wrong schema/version/environment; malformed timestamps/decimals; duplicate and
  conflicting identities; missing/broken protected references.
- A→B→A with concurrent/late events, crashes/restarts, one writer, exact durable
  acknowledgements and forward recovery.
- Archive outage/ambiguous upload/corruption/cancellation, failed retirement,
  reader drainage, final authenticated readback and mutation-authority continuity.
- Actual dashboard/API/SSE parity/reconnect, stale feeds, market boundaries,
  history after retirement and deterministic calculations.
- Deployment failures before/after migration; fencing; actual storage/WAL/temp,
  logs/images/RAM and outstanding sync/backlog accounting.

Retain zero two-second API timeouts, save/heartbeat delays below one second,
feature/input ages within 30 seconds and timely rollover. Small fixtures prove
only their correctness scope. Representative work proves capacity/performance.
The old 5 GiB slot target and 24 GiB transition estimate are not applied PG
limits. Larger qualification packages need explicit resource/time bounds.

PP access used the existing operator key and independently pinned host key. The
current operator /32 was added only to PP SSH after fresh rule comparison; the
old /32 and browser SSH alias were retained. No production rule changed.

Paid AI, trading, hourly work, new infrastructure, database copies/snapshots,
manual WAL/VACUUM shortcuts and Phase 2 remain outside this implementation.

Implementation references: [Docker Ubuntu installation](https://docs.docker.com/engine/install/ubuntu/),
[official PostgreSQL image](https://hub.docker.com/_/postgres),
[PostgreSQL 17 resource settings](https://www.postgresql.org/docs/17/runtime-config-resource.html).
Historical detailed storage evidence is preserved in the
[archived stacked roadmap](https://github.com/JakeMofa/Trading_Bot_Analytics/blob/archive/pr14-stacked-2026-11-12/docs/PLAN/INTELLIGENCE_REBUILD_PLAN.md).

---

## Historical product phases — dated baseline, not current checkpoint

The sections below retain the original roadmap. Their phase/branch and SQLite
statements are superseded where they conflict with the active programme above.
They do not authorize new work or declare current production state.

**Branch:** `codex/intelligence-rebuild-phase0`
**Status:** Active implementation plan
**Primary focus:** Polymarket US BTC 15-minute markets
**Rule:** Keep the existing working collector/evaluation pipeline, rebuild the intelligence layer in measured phases.

---

## How to read this plan

- `[x]` = completed
- `[~]` = in progress
- `[ ]` = not started
- Each phase has a clear goal and definition of done.
- New models stay independent until they prove value on future unseen markets.
- No automated trading is part of this plan.

---

## Current position

**Current phase:** Phase 0 — Stabilize What Exists
**Current branch:** `codex/intelligence-rebuild-phase0`
**Next gate:** finish Phase 0 tests, verify baseline is unchanged, then start the Live State Engine.

### Phase 0 progress already implemented on this branch

- [x] Ensemble weights renormalize over available components.
- [x] Baseline and `ensemble_v1` are stored as separate prediction rows.
- [x] Polymarket ensemble input reads saved `bbo`, `book`, or `stream_book` evidence.
- [x] News ensemble input uses `news_events` with timestamp-safe first-seen/publication checks.
- [x] A `NO_EDGE` research state exists around 50/50.
- [x] Model suggestions no longer imply a real SELL position.
- [x] OpenAI is disabled unless `ENABLE_OPENAI_ANALYST=true`.
- [x] OpenAI failure is non-critical to numerical collection/forecasting.
- [ ] Add/finish Phase 0 unit tests.
- [ ] Run the full test suite and compare baseline metrics before/after.
- [~] Make the dashboard visibly label `ensemble_v1` as experimental.

---

## Master roadmap

| Phase | Status | Build | Main result |
|---|---|---|---|
| 0 | [~] | Stabilize current ensemble / AI layer | Current signals become trustworthy enough for research |
| 1 | [ ] | Live State Engine | Current market state lives in RAM instead of repeated DB reads |
| 1.5 | [ ] | FastAPI service layer | One local async API for dashboard, live state, models, Polymarket adapters, and later Supabase |
| 2 | [ ] | Coinbase trade + L2 ingestion | Real microstructure inputs |
| 3 | [ ] | `microstructure_v1` | Independent order-flow/order-book probability |
| 4 | [ ] | Specialist model framework | Every model uses the same output contract |
| 5 | [ ] | Multi-exchange spot inputs | Cross-exchange confirmation |
| 6 | [ ] | Derivatives inputs/model | Funding, OI, liquidations, basis |
| 7 | [ ] | Supabase/Postgres long-term storage | SQLite stays local/fast while history grows safely |
| 8 | [ ] | Retention / archival | Local DB growth becomes controlled |
| 9 | [ ] | `historical_v2` | Rich leakage-safe historical matching |
| 10 | [ ] | `openai_analyst_v1` | AI analyzes compact current market state |
| 11 | [ ] | Dashboard specialist panels | See every model independently |
| 12 | [ ] | Forward evaluation | Measure every specialist on future markets |
| 13 | [ ] | `meta_model_v1` | Learned final probability instead of hand weights |
| 14 | [ ] | Scale only if needed | Redis/ClickHouse/Redpanda/Neo4j only after measured need |

---

# Phase 0 — Stabilize What Exists

## Goal

Fix the current experimental intelligence layer before adding more feeds or models.

## Checklist

- [x] Preserve `gaussian_distance_v1` as the frozen baseline benchmark.
- [x] Fix ensemble missing-weight normalization.
- [x] Do not let unavailable components silently count as neutral/bearish evidence.
- [x] Store `ensemble_v1` separately from the baseline prediction row.
- [x] Fix Polymarket probability extraction to use actual saved `bbo`, `book`, or `stream_book` data.
- [x] Fix the current news-table mismatch and use `news_events`.
- [x] Enforce timestamp-safe news availability using both publication time and first-seen time.
- [x] Add a `NO_EDGE` state instead of forcing UP/DOWN near 50%.
- [x] Remove fake position assumptions from decision logic.
- [x] Make OpenAI explicitly opt-in.
- [x] Ensure AI failure never affects data collection or numerical forecasts.
- [ ] Add unit tests for every change above.
- [~] Keep the current ensemble visibly labeled **experimental**.

## Definition of done

- Baseline evaluation is unchanged.
- Missing model components cannot distort probabilities.
- Experimental ensemble results are reproducible and correctly sourced.
- OpenAI does not run unless explicitly enabled.

---

# Phase 1 — Live State Engine

## Goal

Move the real-time decision path away from repeated DB queries.

## Live state should contain

- [ ] Active market ID / slug.
- [ ] Price to Beat.
- [ ] Market start/end.
- [ ] Seconds remaining.
- [ ] Current BTC price.
- [ ] 5s / 10s / 30s returns.
- [ ] 1m / 3m / 5m / 15m returns.
- [ ] Rolling volatility.
- [ ] Trade flow.
- [ ] Order-book state.
- [ ] Polymarket UP/DOWN state.
- [ ] Derivatives state when available.
- [ ] Feed freshness.
- [ ] Missing-data flags.
- [ ] Reconnect / source-health state.

## Target live path

```text
WebSocket / REST
       ↓
Python RAM
       ↓
feature calculations
       ↓
specialist forecasts
       ↓
dashboard
       ↓
async persistence
```

## Definition of done

- Current predictions can be produced from RAM state.
- SQLite remains evidence/recovery storage.
- Remote storage is not required for a live forecast.

---


# Phase 1.5 — FastAPI Service Layer

## Goal

Add a lightweight local API around the live-state engine so the dashboard and future services do not query SQLite directly for every update.

FastAPI does **not** make Polymarket or Supabase themselves faster. It helps our system by keeping a long-running async process, reusing connections, centralizing caching/state, and avoiding repeated client-side/database work.

## Target role

```text
Polymarket / Exchanges / News
            |
            v
      async collectors
            |
            v
       Live State RAM
            |
            v
          FastAPI
      /state/current
      /forecast/current
      /models/current
      /health
      /history
      /events
            |
      +-----+------+
      |            |
      v            v
 dashboard      local tools

SQLite <---- persistence ---- FastAPI/service process ---- async sync ----> Supabase/Postgres
```

## Checklist

- [ ] Add FastAPI + Uvicorn dependencies.
- [ ] Keep the live state in the same process or a clearly defined shared-state boundary.
- [ ] Add `GET /state/current`.
- [ ] Add `GET /forecast/current`.
- [ ] Add `GET /models/current`.
- [ ] Add `GET /health`.
- [ ] Add bounded/read-only historical endpoints.
- [ ] Add Server-Sent Events or WebSocket endpoint for dashboard live updates.
- [ ] Keep Polymarket/exchange credentials server-side only.
- [ ] Add connection pooling/reuse for future Postgres/Supabase access.
- [ ] Do not route every market tick through Supabase.
- [ ] Add request/response tests and latency measurements.

## Supabase performance rule

For long-term storage, prefer backend-side Postgres/Supabase access with pooled connections and batched writes. FastAPI should return current state from RAM/local cache; it should query Supabase only for historical/research requests or background synchronization.

# Phase 2 — Coinbase Microstructure Inputs

## Goal

Collect the data needed to see buyer/seller pressure below the candle level.

## Checklist

- [ ] Verify Coinbase trade-feed semantics.
- [ ] Add/verify trade stream.
- [ ] Add Level 2 order-book stream.
- [ ] Maintain local current book.
- [ ] Preserve source and receive timestamps.
- [ ] Preserve missing/freshness state.

## Derived features

### Trade flow

- [ ] Buy volume.
- [ ] Sell volume.
- [ ] Signed volume delta.
- [ ] Trade-count imbalance.
- [ ] Trade velocity.
- [ ] Volume acceleration.
- [ ] Large-trade imbalance.

### Order book

- [ ] Best bid.
- [ ] Best ask.
- [ ] Spread.
- [ ] Top-level bid/ask size.
- [ ] Top 5 / top 10 depth.
- [ ] Bid/ask depth imbalance.
- [ ] Microprice.
- [ ] Liquidity wall changes.
- [ ] Replenishment / withdrawal signals.

## Rolling windows

- [ ] 5 seconds.
- [ ] 10 seconds.
- [ ] 30 seconds.
- [ ] 1 minute.
- [ ] 3 minutes.
- [ ] 5 minutes.

---

# Phase 3 — `microstructure_v1`

## Goal

Create the first independent model using real trade-flow/order-book evidence.

## Output contract

```json
{
  "model": "microstructure_v1",
  "probability_up": 0.37,
  "probability_down": 0.63,
  "confidence": 0.71,
  "fresh": true,
  "reasons": [],
  "version": "1.0"
}
```

## Checklist

- [ ] Train/build without changing `gaussian_distance_v1`.
- [ ] Store outputs independently.
- [ ] Evaluate at T-10m / T-5m / T-3m / T-1m.
- [ ] Preserve abstention when inputs are stale/missing.
- [ ] Do not combine into the final forecast yet.

---

# Phase 4 — Specialist Model Framework

## Goal

Make every intelligence layer plug into the same interface.

## Planned specialists

- [ ] `target_time_v1`
- [ ] `momentum_v1`
- [ ] `microstructure_v1`
- [ ] `cross_exchange_v1`
- [ ] `derivatives_v1`
- [ ] `historical_v2`
- [ ] `news_event_v1`
- [ ] `openai_analyst_v1`

## Standard fields

- [ ] model/version
- [ ] probability_up
- [ ] probability_down
- [ ] confidence
- [ ] fresh
- [ ] reasons
- [ ] contradictions
- [ ] risk flags
- [ ] source timestamps
- [ ] missing-data state

---

# Phase 5 — Multi-Exchange Spot Confirmation

## Goal

Determine whether BTC pressure is broad or exchange-specific.

## Candidate sources

- [ ] Coinbase.
- [ ] Binance (after access/terms verification).
- [ ] Kraken (after access/terms verification).

## Features

- [ ] Cross-exchange price divergence.
- [ ] Momentum agreement.
- [ ] Flow agreement.
- [ ] Volume acceleration.
- [ ] Lead/lag behavior.
- [ ] Exchange-specific anomalies.

## Model

- [ ] Build `cross_exchange_v1`.
- [ ] Store/evaluate independently.

---

# Phase 6 — Derivatives Intelligence

## Goal

Measure leverage/positioning pressure that spot data alone cannot see.

## Inputs

- [ ] Funding.
- [ ] Funding change.
- [ ] Open interest.
- [ ] OI change.
- [ ] Long liquidations.
- [ ] Short liquidations.
- [ ] Perpetual/futures basis.
- [ ] Options/skew only later if useful.

## Model

- [ ] Build `derivatives_v1`.
- [ ] Evaluate independently.

---

# Phase 7 — Storage Upgrade: RAM + SQLite + Supabase/Postgres

## Goal

Keep live analysis fast while allowing history to grow for months/years.

## Storage responsibilities

| Layer | Purpose | Examples |
|---|---|---|
| RAM | Live reflexes | current price, current book, rolling windows, current model state |
| SQLite | Local operational store | recent raw data, snapshots, predictions, recovery, sync queue |
| Supabase/Postgres | Long-term memory | markets, features, predictions, model outputs, outcomes, AI analyses, evaluation |

## Important rule

Supabase must **not** be in the critical live prediction path.

Correct:

```text
feed → RAM → prediction → SQLite → async Supabase sync
```

Avoid:

```text
feed → Supabase → query Supabase → prediction
```

## Supabase checklist

- [ ] Design schema.
- [ ] Create sync metadata/queue locally.
- [ ] Idempotent upserts.
- [ ] Stable source IDs.
- [ ] Batch sync.
- [ ] Retry/backoff.
- [ ] Offline-safe operation.
- [ ] Sync health visible in dashboard/ops.
- [ ] Historical backfill from existing SQLite.
- [ ] Verify row counts / checksums before deleting anything locally.

---

# Phase 8 — Retention / Local DB Growth

## Goal

Stop the local DB from growing forever while preserving useful research data.

## Initial retention idea

| Data | Local retention | Long-term |
|---|---|---|
| Raw full order-book events | ~1–3 days initially | normally no |
| Raw trades/ticks | ~7–30 days initially | optional archive |
| 1m candles | keep | yes |
| Derived feature snapshots | keep | yes |
| Markets / targets / outcomes | keep | yes |
| Predictions | keep | yes |
| Specialist outputs | keep | yes |
| AI analyses | keep | yes |
| Evaluation results | keep | yes |
| News/event metadata | keep | yes |

## Safety rules

- [ ] No deletion until cloud sync is verified.
- [ ] No deletion until backups/recovery are tested.
- [ ] Retention must be configurable.
- [ ] Evidence needed for reproducibility must not be deleted.
- [ ] Use compaction/aggregation where appropriate.

---

# Phase 9 — `historical_v2`

## Goal

Compare the current state with prior markets using richer, leakage-safe features.

## Comparable state

- [ ] Distance to target.
- [ ] Time remaining.
- [ ] Momentum.
- [ ] Volatility.
- [ ] Order flow.
- [ ] Book imbalance.
- [ ] Cross-exchange agreement.
- [ ] Derivatives.
- [ ] Polymarket probability.
- [ ] Data quality/regime flags.

## Rules

- [ ] One eligible state per prior resolved market.
- [ ] Comparable relative checkpoint.
- [ ] No future leakage.
- [ ] Outcome must have been knowable only after that prior market ended.
- [ ] Store match provenance.

---

# Phase 10 — `openai_analyst_v1`

## Goal

Make AI analyze the current market rather than mostly comment on one ensemble number.

## AI receives one compact state

```json
{
  "market": {},
  "target_time": {},
  "momentum": {},
  "volatility": {},
  "order_flow": {},
  "order_book": {},
  "cross_exchange": {},
  "derivatives": {},
  "polymarket": {},
  "historical": {},
  "news": [],
  "model_outputs": {},
  "data_health": {}
}
```

## AI output

```json
{
  "up_probability": 0.31,
  "down_probability": 0.69,
  "confidence": 0.74,
  "market_regime": "short_term_bearish",
  "main_drivers": [],
  "contradictions": [],
  "risk_flags": [],
  "summary": ""
}
```

## Trigger policy

- [ ] New market.
- [ ] Material state change.
- [ ] Strong model disagreement.
- [ ] Timely major event.
- [ ] Bounded refresh, roughly 30–60 seconds if useful.
- [ ] Spending/call limit.
- [ ] Fully optional.

---

# Phase 11 — Dashboard Specialist View

## Goal

Make the dashboard explain what every model thinks.

## Example

```text
TARGET / TIME        DOWN 82%
MOMENTUM             DOWN 69%
MICROSTRUCTURE       DOWN 77%
CROSS EXCHANGE       DOWN 68%
DERIVATIVES          DOWN 59%
HISTORICAL           DOWN 66%
OPENAI ANALYST       DOWN 72%
POLYMARKET           DOWN 73%

CONSENSUS:
DOWN

MODELS AGREEING DOWN:
7 / 8

CONTRADICTION:
Derivatives are less bearish.
```

## Add

- [ ] Strongest positive/negative drivers.
- [ ] Contradictions.
- [ ] Risk flags.
- [ ] Feed freshness.
- [ ] Missing signals.
- [ ] NO EDGE.
- [ ] What changed timeline.

---

# Phase 12 — Forward Evaluation

## Goal

Collect enough future evidence to know what actually works.

## Checkpoints

- [ ] T-10m
- [ ] T-5m
- [ ] T-3m
- [ ] T-1m
- [ ] T-30s (optional after stability)

## Metrics

- [ ] Brier score.
- [ ] Log loss.
- [ ] Calibration.
- [ ] Directional accuracy.
- [ ] Coverage / abstention.
- [ ] Confidence buckets.
- [ ] Regime performance.
- [ ] Model disagreement performance.

## Compare against

- [ ] 50/50.
- [ ] `gaussian_distance_v1`.
- [ ] Polymarket.
- [ ] Each specialist.
- [ ] OpenAI.
- [ ] Future meta-model.

---

# Phase 13 — `meta_model_v1`

## Goal

Replace arbitrary hand-weighted ensemble logic with weights learned from forward evidence.

## Candidate first models

- [ ] Logistic regression.
- [ ] XGBoost / LightGBM.

## Rules

- [ ] Chronological train/validation/holdout.
- [ ] Never train on holdout.
- [ ] Every specialist remains inspectable independently.
- [ ] Only promote if it improves out-of-sample metrics.
- [ ] Keep fallback to simpler models if meta-model inputs are stale.

---

# Phase 14 — Scale Only If Needed

Do not add infrastructure because it sounds sophisticated.

Only upgrade when measured need appears:

| Current | Later if needed |
|---|---|
| Python RAM | Redis |
| Direct async/WebSockets | Redpanda/Kafka |
| SQLite + Postgres | ClickHouse for large time-series analytics |
| SQLite/Postgres relationships | Neo4j |
| FTS/structured retrieval | pgvector only if semantic search proves useful |

---

# Final Target System

```text
                         LIVE INPUTS

 Polymarket   Coinbase   Other Spot   Derivatives   News
      |           |           |           |          |
      +-----------+-----------+-----------+----------+
                              |
                              v
                       INGESTION LAYER
                    WebSockets + REST APIs
                              |
                              v
                       LIVE STATE ENGINE
                         Python / RAM
                              |
                              v
                       FEATURE ENGINE
                              |
          +-------------------+-------------------+
          |                   |                   |
          v                   v                   v
      Target/Time        Microstructure       Derivatives
      Momentum           Order Flow           Cross Exchange
      Volatility         Order Book
          |                   |                   |
          +-------------------+-------------------+
                              |
                  +-----------+-----------+
                  v                       v
             Historical v2          OpenAI Analyst
             long-term DB           compact live state
                  |                       |
                  +-----------+-----------+
                              |
                              v
                       SPECIALIST OUTPUTS
                              |
                              v
                         META MODEL
                              |
                              v

                       BTC 15M FORECAST

                       UP      xx%
                       DOWN    xx%
                       CONF    xx%

                              |
                              v
                    STORE + EVALUATE
                              |
                              v
                   OFFICIAL MARKET OUTCOME
                              |
                              v
                      LEARN / RETRAIN
```

---

# Immediate work order

- [x] **P0.1** Fix ensemble weight normalization.
- [x] **P0.2** Keep baseline and ensemble rows separate.
- [x] **P0.3** Fix Polymarket component source.
- [x] **P0.4** Fix news source/schema.
- [x] **P0.5** Add NO_EDGE.
- [x] **P0.6** Make OpenAI explicit opt-in.
- [ ] **P0.7** Add Phase 0 tests.
- [ ] **P1.1** Build Live State Engine.
- [ ] **P1.5.1** Add FastAPI service layer around current state/forecast/health.
- [ ] **P1.5.2** Add SSE/WebSocket live dashboard endpoint.
- [ ] **P2.1** Add/verify Coinbase trades + L2.
- [ ] **P3.1** Build `microstructure_v1`.
- [ ] **P4.1** Add specialist interface.
- [ ] **P5.1** Add second spot exchange.
- [ ] **P6.1** Add derivatives feed.
- [ ] **P7.1** Design Supabase schema.
- [ ] **P7.2** Build async SQLite → Supabase sync.
- [ ] **P8.1** Add retention controls.
- [ ] **P9.1** Build `historical_v2`.
- [ ] **P10.1** Build `openai_analyst_v1`.
- [ ] **P11.1** Add specialist dashboard.
- [ ] **P12.1** Run forward collection/evaluation.
- [ ] **P13.1** Train `meta_model_v1`.

### PP live workflow dispatch choice correction, November 19 UTC

The first ON submission for pp.17 received GitHub HTTP 422 before a workflow was created. The operation choice used bare YAML `on` and `off`. Both background workers stopped and PP confirmed the collector OFF. A dedicated regression now requires four quoted string choices in the manual workflow. The installed PP controller and application image are independently bound to pp.17. The dispatch failure provides no live-collection evidence.

### PP.17 live collector stopped at a market boundary, November 19 UTC

CD run 44474562747 and READY_OFF 44474879676 qualified image `6f76adb3…`. The hosted repair and independent readback matched all 5,268 initial PP envelopes. Live ON 44476959330 then collected from the official feeds, published forecasts and independently verified 50 new hosted envelopes. At 07:15:34 UTC, with more than an hour left on the lease, the private operator reported `polymarket_bbo.invalid_or_unavailable` as discovery entered the 07:15 market. The collector had stopped itself before the observer sent OFF. Both background workers stopped. A retained all 11,041 raw rows, 11,989 structured rows were acknowledged, and none remained pending. A did not seal, B did not start, and no raw partition retired. At 07:10:14 the Coinbase input measured 41.492 seconds old, and the app truthfully abstained. [Session evidence](evidence/pp17-live-boundary-stop-2026-11-19.json)

A read of the same market's official `/book` endpoint exposed a reproducible parser defect: the fallback returns `bids[].px`, `offers[].px` and `transactTime`, while the collector expected a flat BBO response. The rejected live body was never stored, so the precise wire variant remains unknown. The successor parses both formats, records the book's exchange transaction time distinctly, and allows the next scheduled discovery following a matching empty book or a double 404. Invalid identities, prices, timestamps and oversized responses still stop collection with a specific diagnostic. A concurrent regression kept Coinbase writing through two missing-book responses before the first new-market quote. Both official endpoints subsequently passed a read-only translation for market 2680845. Full PP handoff, archive and retirement remain open.

The PP quote poll waits until its next scheduled cycle after an empty book, missing route, timeout, connection error, 429 or 5xx. A supervised regression exercises all six with a continuing Coinbase write and verifies that the first new-market quote is saved under its own identity. Authentication, malformed data, identity mismatch and write failures still stop the session.

## PP collector control under lifecycle connection pressure

PP18 exposed connection contention during archival and lease monitoring. The source correction checks the exact collector session and database expiry with the PP application role in a read-only transaction. Each recurring worker reuses its advisory-lock connection for short local transactions and releases transaction locks before remote I/O. The PP controller can release an owned worker of the same build to reprove a failed durable OFF within its original deadline. An isolated PG17 fixture filled all three lifecycle connections, rejected a fourth, preserved ownership checks, detected genuine expiry, and proved durable OFF after freeing one connection. The PP deployment and sustained B run require separate evidence.

### PP.18 retirement diagnosis and default-off session reuse, November 19 UTC

PP18 completed A→B and remote raw archival, but final fresh proof returned HOLD
`archive_limit` around 240 seconds and retained A. That trial did not satisfy the
original seal-plus-30-minute retirement condition. Standalone inventory took
20.009 seconds for 63 structured pages/57 raw objects; the final attempt has no
phase trace sufficient to attribute the timeout precisely.

A source-only successor adds bounded sanitized phase accounting to fresh proof
and a separate exact default-off retirement session reuse flag. The existing
240s/128MiB/192-request caps, short per-page read-only transactions, identity and
revision/projection checks, fail/discard behavior, and seal deadline remain.
Three matched isolated full-worker readback pairs preserve exact raw/A/newer-B
bytes and logical charges while reducing two physical opens to one; injected
setup latency produces 0.478–0.497s reused versus 0.689–0.713s cold. Those local
results establish correctness under reuse, not a hosted end-to-end timing pass.
No deployment, permit retry, deletion, binary codec, policy or clock change is
included. [Qualification and limitations](PP_RETIREMENT_PHASE_REUSE_2026-11-19.md).

### Retained A read-only replay candidate, November 19 UTC

An expired sealed A cannot use the two-market destructive verifier for a new
240-second timing measurement without correctly hitting the original seal
window. A separate finite read-only audit candidate preserves that behavior,
uses the existing reader role and one local snapshot/ACCESS SHARE lock, and
reuses the actual raw/local/rich structured proof under unchanged operation
caps. It records the original deadline separately and always denies retirement
and original-trial authority. Startup verifies existing SELECT grants locally
and remotely; no grants or host/deployment changes are included. The planned
exact PP18 replay is 57 raw objects + 63 structured pages, 28,411 raw / 31,162
structured rows, with 122 minimum logical requests including authenticated
permission preflight. Hosted timing remains unmeasured pending released source
and sealed's coordinated host window. [Candidate scope and native controls](PP_RETAINED_ARCHIVE_AUDIT_2026-11-19.md).

## PP19 controller identity

The dedicated PP deploy identity verified the release controller built from `414e3c232ba54d61bc4a71e8315fd3d1b1e620e3` in [run 44502043684](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44502043684). The previously installed controller is retained for recovery. This proof qualifies the controller binding. PP19 application deployment and the read-only audit of retained A still require their own results.

### PP.19 latest-receipt tail diagnosis and guarded candidate, November 19 UTC

The read-only retained-A audit verified all 57 raw objects, then held on its
first 500 structured page after 4.711504s. Latest-receipt lookup took 2.050960s;
cycle time remained 172.490s. Independent actual plans scan 42,133 receipts for
73 keys and spill sorts. Separate runtime-role cumulative statistics show a
1950.347ms server maximum, supporting a genuine metadata-query tail without
attributing one individual statement to that audit.

The source candidate keeps rank default and adds an exact audit-only opt-in
for tie-preserving lateral probes plus a hash/exact-identity index. Startup and
per-page ABI validation reject absent/wrong/invalid indexes; the per-page check
is fused into the existing checkpoint query, adding no wait or SQL statement.
Generated 42k/250k metadata probes avoid sort spills and match rank semantics;
modeled full rich pages improve only slightly at 42k and more at 250k. Receipt
write WAL and index storage increase. No hosted DDL, flag activation, grant,
auth/cap/clock change or retroactive trial pass is included. [Evidence and
standalone concurrent migration/rollback gates](PP_RECEIPT_LATEST_INDEX_2026-11-19.md).

### PP.20 hosted index and generated deployment smoke, 2026-11-19

The authorized concurrent index build on hosted structured receipts completed.
A new read-only connection verified its exact index definition and its ready,
valid and live flags. It occupies 4,087,808 bytes. The standalone operation
left the Supabase migration ledger untouched. Reconcile that version against
the existing index before any future bulk migration.

Release `v0.2.0-pp.20` at `b7b4c9f` passed source and preprod CI. CD
passed its migration and schema checks, then stopped during generated
acceptance. The shared `generated-pp` test origin had 9,997 pending
structured records. Two generated markets and one candle reached the 10,000
admission limit before the smoke could query the dashboard. The smoke process
exited with a generic child error. The count, last three committed rows and
the application's admission rule independently establish why the next new
candle is blocked. The separate `pp-live-pp` origin had 42,133 acknowledged
records, zero pending and collection OFF. Recovery stopped the candidate and
preserved PostgreSQL, including 28,411 sealed A rows and 9,784 B rows.

The generated test origin needs a bounded lifecycle across repeated releases.
The indexed 500-row readback timing and the retained-A verification outcome
remain open. Preserve the original expired trial verdict and the generated
records until their disposition is tested.
[CD run](https://github.com/JakeMofa/Trading_Bot_Analytics/actions/runs/44510969827)
and [sanitized measurements](evidence/pp20-index-and-smoke-2026-11-19.json).

### PP20 indexed retained archive replay

The exact PP20 candidate image ran in an isolated read-only container while the
failed deployment's application services were stopped and the collector was OFF.
The candidate remained fenced from normal operation. The installed Supabase
index passed its definition and validity checks before the replay.

- The first 500-record read completed in **2.729 seconds**. The same page took
  **4.712 seconds** on PP19. Latest-receipt selection fell from **2.051 seconds**
  to **0.134 seconds**.
- All **57 raw objects** matched the retained partition and **62 of 63** structured
  pages completed. The final checkout held with **0.392 seconds** remaining in
  the 240-second operation, at **122 requests** and **53,777,944 logical bytes**.
  The whole replay held. The original seal deadline stayed expired and local
  retirement remained unauthorized.
- Exact revision reads accounted for **71.052 seconds** across the completed
  pages. Measure receipt and revision transfer and canonical validation separately
  before selecting a further optimization. Keep the per-page and whole-operation
  limits.

[Sanitized replay evidence](evidence/pp20-indexed-retained-audit-2026-11-19.json)

### Generated smoke pending-capacity candidate, November 19 UTC

PP20 exposed a persistent generated backlog: 9,997→10,000 pending rows under
`generated-pp` blocked the next candle before API smoke, independently of the
42,133 acknowledged/zero-pending live rows. The source candidate gives generated
smoke an append-only local PostgreSQL envelope destination, committed bytes and
independent authenticated READ ONLY exact readback before genuine source ACK.
Existing source/raw data and the 10,000 pending cap remain. Generated bootstrap
must prove 128 admission slots before service start, acceptance checks before
seeding, and periodic generated cycles consume pending work under fixed cycle
and storage limits. Live mode/probes do not enable this capability; no cloud
receipt or raw-retirement authority is produced. Source/schema/profile/native
qualification passed; no host/cloud/apply action occurred. Fenced-runtime
forward bootstrap stays a separate reviewed operator task. [Storage scope,
constraints, faults and retained-data proof](PP_GENERATED_STORAGE_CAPACITY_2026-11-19.md).


### Generated smoke controller inventory correction, November 19 UTC

PR #177 full Linux CI exposed an additional controller inventory fault after
migration: the application role correctly lacks SELECT on generated storage.
The inventory now uses the existing reader credential for that table in the
same bounded READ ONLY query shape; migration preservation/recovery comparisons
and runtime grants stay unchanged. Targeted controls cover clean/upgrade table
presence and authenticated reader selection. A local Ubuntu nested-Docker
diagnostic reproduced the exact permission failure, with its disk-gate
substitution explicitly excluded from qualification. Exact-source hosted CI
and the separate PP fenced-runtime task remain required.
[Diagnosis, scope and limitations](PP_GENERATED_STORAGE_CAPACITY_2026-11-19.md).

The corrected controller passed both clean-volume and existing-schema local
nested-Linux diagnostics at `4158ff2` under the documented disk-gate limitation.
Hosted follow-up found the lifetime-inventory SQL fixture also needed the reader
hook; it now exercises the actual reader login and READ ONLY transaction while
retaining its temporary outbox fixture. Exact-source hosted qualification is
rerun; this does not change runtime source or grants.

### Repeated PP rotation and application replay acceptance

Run A across two complete 15-minute markets, then B across two complete
15-minute markets. Verify and retire sealed A while B writes. Then switch to a
fresh A generation and verify and retire sealed B while fresh A writes. Each
sealed generation has its own 30-minute seal-to-removal deadline. The one-switch
PP18 rehearsal did not implement the second leg. The second-leg test must prove
that its bounded session covers both market pairs and final verification.

After retirement, replay one bounded 15-minute research window through the
application's historical read path. Match the exact captured input identities
and values, saved features, forecasts and official outcome labels across
active, sealed and retired generations. Key provenance by origin and
generation UUID. Exclude inputs unavailable at the forecast cutoff and join
later official outcomes only as labels. Check exact input and feature parity
against the same window before retirement and report gaps or duplicates.
Archive integrity and application replay each require their own evidence.

### PP21 controller identity and fenced forward procedure, November 19 UTC

Read-only PP inspection confirms the preserved PP20 stopped profile, exact 10,000
pending generated rows, 42,133 acknowledged live rows, both collectors OFF, and
unchanged live A 28,411/B 9,784 raw rows. The exact 0219819 code-only controller
transfer installed 9a7b with previous 1e10 retained and no DB/authority change.
Dedicated identity run 44557716430 passed. The qualified profile now binds 9a7b.
A separate source candidate supplies a one-use, PP20-state-pinned forward
bootstrap: unchanged migration inventory, migration4, genuine generated storage
readback/ACK/headroom, full smoke and failure fencing, with separate operator
receipts that cannot replace normal CD. Ledger 4 is a forward compatibility
boundary; no old-image or DB rollback, A/B deletion, cloud action, live ON or
renewed expired-trial authority is included. Actual reader SQL/native controls
pass; host migration/bootstrap and normal exact-source CD remain pending.
[Procedure, compatibility and gates](PP21_FENCED_FORWARD_BOOTSTRAP_2026-11-19.md).

### PP21 generated recovery and normal deployment completed, November 19 UTC

Exact release `v0.2.0-pp.21` at `c1da8d6` passed merged-source Linux/controller
CI 44560442424, CI Preprod 44561420990 and create-only publication 44561555039.
The actual PP20-state-pinned operator preflight and separately authorized
forward bootstrap passed, applying migration4 and genuine generated-local
storage/readback/ACKs with no DB restore. Separate normal CD 44562705669 then
passed all checks; final image is `880c013e…`, controller 9a7b. The operator
receipt remained explicitly outside normal CD acceptance.

Independent post-CD reader fingerprints matched all 38,510 original raw rows,
all 10,000 original generated source bodies (only permitted genuine ACK metadata
excluded), all 42,133 live rows/ACKs and live core/A-B/writer metadata. Live A
remains 28,411 raw rows, B 9,784; outcomes honestly remain 0. Generated snapshot:
10,416 total/6,834 pending/3,166 free admission slots, 3,582 stored envelopes,
zero ACKs without exact source-equivalent stored envelopes and valid byte hash.
Both collectors remain OFF/session NULL. Existing history-reader eligibility is
bound to the final exact source/image without changed credentials/grants.
This closes generated recovery/deployment, not a new real collector session,
30-minute observation, cloud/index change, raw deletion or original expired A
trial/retirement pass. Schema 4 compatibility and preserving all genuine ACKs
remain mandatory. Source freeze released only after these proofs.
[Completed procedure and exact sanitized receipts](PP21_FENCED_FORWARD_BOOTSTRAP_2026-11-19.md).

### November 19 — source-only point-in-time application parity prototype

Added an unregistered offline composition for one reviewed 15-minute market
window, preserving captured Polymarket inputs and exact saved feature/forecast
links across collecting, sealed and retired raw generations. Snapshot publication
availability requires independently reviewed protected calculation-input evidence;
`as_of` alone is insufficient. Delayed/future inputs are excluded or rejected and
official outcomes remain separate labels under their own cutoff. Seven generated
tests pass, including actual native PG17 partition retirement plus independent
local history_v2 receipt/envelope readback; 29 relevant existing tests pass.
No cloud/host/runtime/API/retirement activation occurred. Single-generation and
reviewed-manifest bounds do not establish full historical coverage or runtime
application parity. [Evidence, interfaces and remaining gates](PP_POINT_IN_TIME_RESEARCH_PROTOTYPE_2026-11-19.md).


### PP21 complete retained-A read-only verification, November 19 UTC

A one-off diagnostic used the immutable deployed PP21 image and the exact
CI-qualified canonical-byte-reuse transport from source `308bfcf`. All 60
backend files were checked against that source before imports/database use;
only the reviewed transport differed from the regular PP21 image. The normal
services stayed on PP21; generated services remained running and collection
remained OFF. No normal deployment, DDL/index change, permit, detach/drop,
live ON, paid AI or cloud data write occurred.

All 57 raw objects / 28,411 rows and all 63 structured pages / 31,162 rows
verified. Core work took 214.390169 s with 25.609910 s remaining under its
240-second budget; the attached-container interval was 219.458 s. The first
scoped 500-row read (73 distinct projection keys) took 2.163305 s under four
seconds. The largest structured-readback phase was 3.547267 s. The audit charged
122 requests and 53,779,250 logical bytes; nested phase totals overlap and are
not additive elapsed times.

Independent before/after fingerprints matched A/B raw data and generation
metadata, A's 31,162 outbox rows including acknowledgement state, all 57 A
manifests, live writer state and zero outcomes. The diagnostic container exited
zero and was removed. The original seal deadline was already expired;
`original_trial_satisfied=false` and `retirement_authorized=false` remain
unchanged. A fresh full A→B→fresh-A trial and deterministic history parity are
still required. Prior PP19/PP20 holds remain historical evidence, and this
single result does not establish a causal whole-audit speedup percentage.
[Source, operator receipt and qualification boundaries](PP21_CANONICAL_RETAINED_AUDIT_2026-11-19.md).


### November 19 UTC — source-only delayed-discovery continuity correction

Transient Polymarket US discovery GET failures previously escaped the market
cycle and stopped all feeds even though matching empty discovery and quote
unavailability already waited for the next scheduled poll. Discovery 404, 429,
5xx, timeout and transport failures now wait for that same bounded cadence.
No source event, timestamp or replacement identity is synthesized. Authentication,
malformed/ambiguous/incomplete discovery, invalid quotes, write rejection and
ownership/lease failures remain fatal. Existing deadlines and retry cadence stay
unchanged; temporary source delay never grants storage or retirement authority.

A generated fake-clock supervisor regression uses the actual httpx source clients
across a quarter-hour boundary: old-only listing, 429, 503, timeout, transport
error, double-404 quote routes, empty matching BBO and first exact new-market
quote. Eight normalized Coinbase ticks persist during the gap; the old market
is never queried again and original quote sample times remain intact. The live
source/supervisor/ingest/fence suites pass 39 tests (one native PostgreSQL query
test skipped without its disposable DSNs); Coinbase reconnect/timing suites pass
14. Store already reads the locked writer generation per event and ownership
checks bind the session/lease, so the collector itself caches no active UUID.
Native two-switch rotation and runtime/controller qualification remain separate.
No host/deployment, real collector, cloud or paid AI action occurred.

### November 19 — two-generation offline history evidence contract

Added an offline capture-parity auditor for two exact origin/generation UUID
windows, reusing #185 `ResearchWindow` and the actual dashboard HTTP history
contracts. Five generated tests retain immutable golden collecting/sealed/retired
captures and reject changed exact values/times, duplicate/missing forecasts,
wrong bindings and float coercion. Seven existing research unit tests and fifteen
dashboard evidence tests pass; native PG research skips without an explicit
isolated DSN. This is model retirement with an explicitly generated HTTP store,
not a new native/drop/live two-rotation qualification. No host/cloud/deployment,
collector/lease change, API registration or feature recalculation occurred.
Actual chart remains current/local raw only; context outcomes unsupported;
prediction HTTP omits snapshot IDs. #185's 2,000-row scan cannot cover real
retained A; indexed bounded reading, cross-generation merge where needed, live
labels and recalculation remain gates. Checkpoint 3 stays OPEN.
[Evidence shape, qualification and live gaps](PP_TWO_GENERATION_HISTORY_EVIDENCE_2026-11-19.md).


### November 19 UTC — source-only symmetric exact retirement readback

The two-market verifier previously hardcoded sealed A and collecting B despite
its exact UUID targets and underlying SQL retirement authority already supporting
opposite slots. It now accepts A→B or B→fresh-A only when both slots are valid
and the collecting generation's actual start exactly matches the sealed
generation's actual seal. The two-market permit issuer now checks that same
handoff timestamp. Standard-profile behavior, all request/byte/time limits, each
30-minute seal deadline, admin freeze, one-use exact ticket and environment gates
remain. Migration 0003 and every applied migration checksum are unchanged; the
privileged function already checks opposite slots and exact UUIDs. Profile
windows remain enforced by the existing issuer/verifier layer rather than a new
database authority or migration.

Eleven generated/native controls pass without skips on a fresh disposable local
PostgreSQL 17 fixture with restricted migrator, lifecycle and app logins. Actual
psql issuance and privileged removal succeed first for A while B commits, then
for B while a distinct fresh A commits, consuming two distinct tickets. Wrong
handoff time rejects issuance and verification; an original-A target and used
first ticket cannot authorize B. Separate both-leg raw/structured readback
rejects unavailable raw, corrupt structured records and expired seal windows.
Existing reader drain, protected evidence, rollback, forged checkpoint and permit
reuse tests also pass. Generated transports represent remote archives; these
results are not hosted cloud readback, real-market capture or PP retirement
evidence. No host/deployment, cloud, grants or schema action occurred.

### November 19 — executable read-only HTTP history capture (source only)

Added a loopback-only GET evidence client for exact two-UUID retained/retired
history pairs, with immutable UUID bindings as each becomes known. It uses the
existing `/history/archive/{uuid}` route for both attached sealed/verified rows
and authenticated retired archive rows; no restricted-DB fallback is needed.
Full original HTTP bytes/hashes, exact rows/predictions, state and initial SSE,
UTC/monotonic timings and explicit missing-data gaps are retained under bounded
request/page/byte/deadline limits. Nine network-free tests pass; real host/tunnel,
cloud, permissions and retirement operations were not performed. Current chart
and unsupported context limitations remain open. Existing old verified A plus
disabled collecting B cannot become a fresh A-first trial while both slots stay
occupied; source fences rather than relabeling or retrospectively passing A.
[Executable procedure, source constraints and qualification](PP_HTTP_HISTORY_CAPTURE_2026-11-19.md).


### November 19 UTC — source-only stopped historical B drain candidate

The user requested preserving/draining old PP21 A/B to Supabase before a fresh
trial. Old B remains collecting-disabled, which correctly excludes it from raw
sealed archival. A default-off exact-old-origin local maintenance command now
seals reviewed B only under global admission and worker/writer locks, binding
its UUID/count/epoch and a fresh operation/source receipt. It leaves the writer
pointing to sealed B, creates no successor, changes no A seal, and grants no
retirement or original-trial authority. Identical retry preserves its original
maintenance seal; normal writer activation then rejects the sealed state.

Twenty generated/native tests pass without skips on disposable local PostgreSQL
17.2. Genuine Store capture and an in-flight write prove the OFF/count barrier;
wrong scope/count/epoch, enabled/other collectors and journal rollback preserve
data. Existing bounded structured/raw workers reject corrupt/unavailable
readback, then archive/verify successfully without removal. Retained A metadata
and catalog, raw/core/dedup/source-body evidence remain exact. Hosted release,
actual cloud drain/readback and independently scoped fresh trial remain pending.
No schema/grant/host/cloud operation occurred. [Finite route and limitations](PP_HISTORICAL_DRAIN_SOURCE_2026-11-19.md).

### November 19 — exact fresh-trial cloud authority candidate (source only)

Prepared an additive review-only cloud scope for exact
`pp-live-pp-trial-20261119-01`: separate structured writer/reader NOLOGIN roles,
new independent Storage Auth identities and exact origin-hashed raw path. Existing
old-origin identities/policies/data stay unchanged. Explicit adapter arguments
pin trial DSN role/app name, JWT admin metadata, raw prefix and read-only verifier
behavior; no environment prefix widens cloud access. Six unit controls and six
owned disposable native PG17 tests pass, including genuine immutable receipt/
envelope readback through a separate read-only role. No cloud inventory/mutation,
Auth provisioning, secret deployment, host action or collector activation occurred.
Service wiring, fresh grant/catalog review, actual new identities/secrets, bounded
live API denials/readback and separate old A/B disposition remain prerequisites.
[Policy artifacts, exact dependencies and reversible deployment](PP_TRIAL_CLOUD_ORIGIN_2026-11-19.md).

### November 19 — exact trial cloud application wiring (source only)

Wired structured recurring service, sealed raw worker, retirement CLI and lazy
API archive history to exact trial cloud bindings and fixed independent
writer/reader secret targets. Origin now flows through bounded outbox selection
and Active/SealedStructuredWorker rather than selecting legacy pending rows.
Trial writers/verifier require the reviewed cycle profile/anchor; verifier uses
only the separate read-only SQL/Auth identities and its existing bounded-window
checks. Legacy defaults and fresh readback-before-ACK remain. Eight new generated
wiring controls plus 67 surrounding controls pass (75 total, including six owned
native PG17 policy tests, no skips). No host/cloud call, deployment, secret/grant
application or collector/retirement action occurred. Host Compose integration,
trial-reader proof and actual bounded cloud readback remain separate gates.
[Fixed mount contract, evidence and remaining gates](PP_TRIAL_CLOUD_RUNTIME_2026-11-19.md).

### November 19 — source-only exact trial host preparation

The host-control candidate binds the one exact trial origin and initial-A UUID
into existing enter/ON authority. Permit-bound enter stops generated services,
prepares an exact OFF A under the shared database admission fence, preserves
historic A/B, then proves the trial API/operator OFF. Permit-free leave/OFF never
prepares. Native restricted-role allocation and host/profile/authority fixture
checks pass. Trial ON and legacy cloud sidecars remain explicitly held until
separate exact trial writer/reader credentials and cloud readiness proofs are
integrated; no deployment or host/cloud action is claimed. See
[scope and evidence](PP_TRIAL_HOST_PREPARATION_2026-11-19.md).

### November 19 — exact trial reader attestation and isolated API overlay

Added isolated source-bound v1 trial-reader attestation and an API-only overlay
introducing four dedicated read-only Auth secrets. Authority binds final source,
image, exact trial origin/anchor and distinct Auth UIDs to exact proof bytes.
Proof separates actual hosted old-origin/list/upload/sign/public denials from
native production-origin/replace/move/delete policy denials; no new unperformed
host probe is required. Only the UID credential is read; all four credentials
require fixed ownership/mode/link/size checks. Six generated tests and eight
backend wiring tests pass. No host/cloud call, marker/secret staging or runtime
activation occurred. Host normalized-profile/start integration and final
operator attestation remain separate gates.
[Exact schemas, evidence split and integration contract](PP_TRIAL_READER_ATTESTATION_2026-11-19.md).

### November 19 — source-only exact trial child/readiness continuation

The dedicated trial structured/raw child profiles now mount only their separate
writer identities. Independent API reader attestation selects reader-only Auth
mounts. Root starts remain explicit and source/image/anchor-bound; normal legacy
probe/profile negatives are preserved. ON authority issue and dispatch both
require exact writer proof, independent reader proof and both owned children
running before the existing one-use permit can be consumed. OFF/leave recovery
never depends on optional reader evidence. Generated profile/guard tests pass,
including actual Compose normalization. No collector ON or deployment occurred
in this source milestone. [Proof schema and limits](PP_TRIAL_CLOUD_HOST_2026-11-19.md).

### Branch CI and PR integration (December 1, 2026)

Full source CI runs on main, preprod and codex branch pushes, preserving exact-commit
evidence for environment pipelines. PR integration compares Git trees and runs the
suite for an uncovered head or a different merge tree. Merge groups retain full CI.
A skipped integration suite is not evidence of a successful push. Check the push
result for the current head. Existing branches need the workflow update.

In Actions run 46807298513, PostgreSQL qualification took 375 seconds. The runner
reported 125 seconds for 263 lifecycle tests, 16 seconds for terminal archive
recovery, and 48 seconds for failed trial recovery. No test or timeout was removed.
