# Ownership timeout: diagnosis, repair and sustained acceptance

December 1 update: the actual Benchmark remains `.14` generated/OFF; the
dashboard tunnel has been restored. A named 1 GiB memory profile and guarded
in-place migration are implemented, with native qualification and actual
resource/performance checks pending. No host memory limit has changed.
Follow the [latest checkpoint](INTELLIGENCE_REBUILD_PLAN.md#december-1-2026--dashboard-restored-memory-profile-in-qualification).

November 28 status: the shared-reader fix merged in #270 and `.15` was published,
but adoption is held after a failed current-size recovery rehearsal. The old
`.14` generated OFF profile was restored through the normal controller at
22:00:23 UTC. No `.15` deployment or new collection occurred. See the
[current master checkpoint](INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--shared-reader-merged-adoption-held).

Incident background: `.14` resumed at 13:12:39 UTC and failed again at
14:30:04.056 UTC with `ownership.timeout`. Four-hour acceptance did not pass.
New phase diagnostics and resource evidence are in the
[incident checkpoint](INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--benchmark-14-sustained-check-failed).
The query phase was 85.105 ms; the cumulative check consumed 2,003.143 ms
across admission, connection, retries and worker/future/event-loop phases.
A completed callback does not prove its boolean result. Lease authority
remained valid; CPU scheduling pressure under the 0.25-core operator quota
was observed, with no swap/OOM or container restart. Do not increase the
ownership deadline or restart blindly. Retained A/B and production remain
unchanged; qualification resumes from this incident.

## Persistent private reader candidate — November 28

The implemented candidate keeps **one physical reader connection open** inside
the operator. Ownership, status and feed-preference reads borrow it one at a
time, each in a fresh read-only transaction. Waiting ownership checks get
priority over at most two waiting ordinary reads. The existing two-second
ownership deadline, native worker admission ticket and physical reader budget
remain unchanged; lifecycle/writer credentials and write paths stay separate.

The runtime performs full schema checks with its original reader budget while
OFF, before opening the retained connection. Producer stores and the private
status repository then share the same broker. Each borrow commits or closes
before release and ends idle. A failed transaction is discarded. A failed
physical close quarantines the broker; cancellation cannot free a connection
still owned by a native worker. Process/thread checks reject escaped handles.
Process shutdown closes the retained reader after requesting collector stop;
ordinary collector OFF leaves status available for a later explicit ON.

There is one reconnect attempt for a broken reused socket, only during internal
transaction setup before any caller SQL has been sent. The replacement gets
fresh role/environment checks. Caller SQL is never replayed after failure.
Ordinary reads use local 200 ms statement / 75 ms lock / 500 ms transaction
bounds. These bound server work, not arbitrary Python code holding a borrow;
only the short fixed operator callbacks belong here, not history or audits.
Ownership has its own bounded transaction within the unchanged async deadline.

The desired-feed SELECT alone retries exact SQLSTATE 57014 or 25P04 with the
existing finite three-attempt/backoff policy, using a fresh transaction each
time. Native tests prove a preference and OFF changed during backoff are seen.
It never returns cached preferences. Persistent failures, permission/identity
errors and other failures retain their previous refusal behavior. This retry
does not apply to ownership, status endpoints or state-changing commands.

Diagnostics now retain each native attempt's true/false/capacity/error category,
native duration and worker-to-loop resume delay. This avoids treating the old
cumulative `worker_complete` phase as proof of the final callback's outcome.
Late results still cannot authorize collection, even when the native result
was true. Records include neither exception text nor credential values.

- [x] Implement shared reader, startup/shutdown wiring and bounded diagnostics.
- [x] Pass native PostgreSQL 17 tests for fresh UUID/expiry/OFF, priority across
  real status/preferences, reconnect-before-caller-SQL, SQL failure without
  replay, transaction timeout, cancellation, close failure and handle affinity.
- [x] Pass actual runtime native wiring: one reader backend across status and
  producer reads, IDLE between transactions, closed on process shutdown.
- [x] Independently review physical accounting and the preference retry boundary.
- [x] Run final backend discovery: 754 tests / 67 expected skips / no failures;
  all 14 new native shared-reader/preferences/runtime cases ran without skips.
- [x] Merge #270 (`8dd3d5d`), pass exact merged CI 46164241634 and publish
  `.15` in 46188030402. Deterministic controller bytes match installed `a8045102`.
- [x] Capture current A and all 20 retained generations. The current baseline
  is 334,597 verified ACKs, zero pending, high-water 660,573, and 315,557 raw rows.
- [x] Attempt actual current-size recovery. Fencing took 21.568 s, the first
  full inventory completed at 94.499 s, and the second refused at 157.215 s
  under the 180 s budget's internal reservation. The first proof matched;
  the second did not complete, so adoption remains blocked.
- [x] Restore old generated OFF using installed `.14` `transition-v1 leave`.
  The actual `PP_GENERATED_RESTORED` receipt reports PostgreSQL not recreated,
  collector/cloud/retirement OFF, and unchanged current-A counters afterward.
- [x] Verify complete retained/current fingerprints again after restoration:
  all 20 retained generations and current A match in 91.534 s. Same PostgreSQL,
  epoch 11/OFF, 334,597 ACKs, high-water 660,573, zero pending and no live authority.
- [ ] Qualify a Benchmark PostgreSQL memory experiment before another adoption
  attempt. Under the 512 MiB cap, the 72.596 s first scan recorded cache
  refaults and 12.434 s I/O-full pressure, with zero OOM/swap and host RAM available.
  Compare 1 GiB using the same complete proofs, CPU, SQL/role/temp limits and
  deadlines. A separately reviewed resource profile is required: the current
  controller explicitly binds 512 MiB. Do not change Docker memory and reuse
  its old acceptance as if the profile were unchanged.
- [ ] Pass current-size recovery/adoption and fresh Benchmark observation.
  The shared-reader candidate has not been deployed.
- [ ] Repeat four hours and 24 hours; if delivery latency remains problematic,
  compare the operator CPU allowance separately on the same VM.

[Actual implementation benchmark](evidence/benchmark-shared-private-reader-local-2026-11-28.json):
80 identical synchronous callbacks per reader on disposable PG17 / local Unix
socket. Fresh login median **2.739 ms**, p95 **5.374 ms**; shared reader median
**0.163 ms**, p95 **0.244 ms** (one backend PID; fresh OFF observed). The first
shared call includes initialization. This excludes VM/network/CPU-quota/executor
and event-loop contention; it is not a predicted Benchmark latency or long-run
acceptance. No container CPU allowance or live data was changed for this test.

Official guidance checked for this design:
[psycopg concurrent operations](https://www.psycopg.org/psycopg3/docs/advanced/async.html),
[transaction management](https://www.psycopg.org/psycopg3/docs/basic/transactions.html),
[PostgreSQL 17 transaction isolation](https://www.postgresql.org/docs/17/transaction-iso.html),
and [transaction/statement timeout semantics](https://www.postgresql.org/docs/17/runtime-config-client.html).
Connection reuse is compatible with fresh reads; serialization must cover the
whole transaction because cursors on one psycopg connection share transaction
and error state. No long-lived read transaction is kept between borrows.

### Separate PostgreSQL memory comparison

Keep collectors OFF for this comparison. First bind the exact PostgreSQL
container, process, volume, frozen records and old 512 MiB resource settings.
An optional temporary 1 GiB diagnostic may measure identical full read-only
proofs using a separately reviewed exact resource verifier. It cannot use the
old controller's 512 MiB acceptance as authority for CD or collection. Keep
CPU, SQL timeouts, role caps, temporary-file limits and no-swap policy fixed.
Record cache/refaults, I/O/CPU/memory pressure, available host RAM and complete
proof equality. Do not clear Linux caches to manufacture a cold measurement.

If measurements justify adoption, qualify a named Benchmark-only resource
profile and a two-field PostgreSQL Compose overlay. Resolve the same exact
profile in configuration checks, actual container checks, recovery and CD
receipts. Keep ordinary PP and production at their existing defaults. Bind a
resource migration to the same container/process/data and test partial failure
and source/profile mismatch. Requalify the actual 180 s recovery and normal
generated CD before admitting collection.

Rollback must not blindly shrink a populated cgroup: even with writers OFF,
reclaim can kill a backend. Prove safe reclaim/headroom and unchanged process,
or hold the diagnostic OFF for a separately qualified controlled restart.
Neither a profile experiment nor a passing current-size rehearsal proves
unbounded history growth or 72-hour rotation. Both this comparison and the
shared reader still need fresh live acceptance after normal deployment.

## Evidence and objective

Benchmark `.13` stopped at 09:51:04.539628 UTC with `ownership.timeout`,
although its preceding renewal granted authority until 09:53:03.485334.
At the last captured status, A was OFF with 235,755 verified ACKs and zero
pending. This is distinct from the corrected status503 renewal failure.
The narrow PostgreSQL logs do not identify a native query or capacity error.
See the [incident checkpoint](INTELLIGENCE_REBUILD_PLAN.md#november-28-2026--later-ownership-deadline-failure-benchmark-off).

Keep collection responsive under the normal three-feed, dashboard and archive
workload while preserving exact producer identity and database-enforced write
authority. A real ownership loss must still stop unauthorized writes.
No design can promise collection through arbitrary database/host failure;
record missing coverage rather than implying that live display equals saved data.

## 1. Identify which phase exceeds the deadline

- [x] Add bounded monotonic timings for scheduling, reader admission,
  connection/environment validation, ownership SQL and physical close.
- [x] Distinguish the outer async deadline from native SQLSTATE57014, reader
  admission failure, connection failure and a false ownership result.
- [ ] Correlate failures with event-loop delay, executor queue delay and
  per-container CPU throttling/pressure. Do not attribute an interval's entire
  throttling total to a single request.
- [x] Record late worker completion after cancellation. A timed-out
  `asyncio.to_thread` call can continue holding a physical database connection.
  It must neither release its budget early nor grant authority on late success.

Current code puts all of those phases inside a two-second outer deadline while
libpq connection establishment alone permits five seconds. Private reads share
one reader slot and ownership uses the default thread executor. These are
design risks, not a demonstrated cause of the 09:51 stop.

Deliverable: a regression that reproduces each delay class and a diagnostic
record naming its phase without keys, DSNs, payloads or unbounded logging.

## 2. Qualify the smallest control-path repair

The first implemented candidate is smaller than the retained-reader proposal:
it isolates ownership from the default ingestion executor with one lazy,
process-wide worker and at most one outstanding native call. Cancellation does
not return its ticket until the native future really finishes. It keeps the
existing fresh physical database connections, private reader allowance and
two-second check. Native fixtures reproduce default-pool starvation, but do
not establish it as the cause of the real 09:51 failure. A reused private
connection remains a follow-up if measured admission/connect phases justify it.

The candidate also checks the monotonic deadline after receiving a result.
A delayed event loop can otherwise deliver ready True before processing an
overdue timer. That result is rejected, even though its SQL itself was fast.
Structured diagnostics separate this deadline from native SQLSTATE57014 and
callback timeouts; late native completion never reinstates authority.

All ten focused scheduling/phase/deadline/import tests passed locally using
native disposable PostgreSQL 17 where required. Independent review found and
verified fixes for late event-loop delivery and migration-only import isolation.
The pre-existing controller suite passed 332 cases (nine skips), and CI-control
tests passed 58 cases. Full backend discovery passed 735 cases (67 environment
skips). PR #263 merged as `ca2e082` after its exact head source and PR CI passed.
The final combined release still needs exact-source CI and live acceptance.
The isolated executor applies to continuous ownership checks; activation and
durable-OFF callbacks retain their existing default-executor paths.

Retained-reader alternative, only if phase evidence justifies it: replace repeated physical
connection setup with one serialized private read service using the existing
operator reader allowance. Give it a dedicated worker so feed/background work
cannot fill its executor queue. Prioritize ownership reads ahead of queued
status/preferences reads, and bound the latter; a running SQL call cannot be
preempted merely by queue priority.

- [ ] Reuse at most one private reader connection, with a fresh read-only
  transaction/snapshot for each job. Validate role/environment on connection
  establishment and every reconnect. Never share a transaction across callers.
- [ ] Preserve current exact-origin/session/expiry checks and per-write fences.
  No cached ownership, false-owner retry or deadline increase.
- [ ] Bound queue length and individual operations so status work cannot consume
  the entire ownership deadline. Refuse excess optional reads explicitly.
- [ ] On connection failure, close before replacement; reconnect only within
  the existing aggregate check allowance. If fresh proof cannot be obtained,
  retain the safe stop and report the exact reason.
- [ ] Preserve the reader-role limit of four: public API two, private operator
  one, serialized host diagnostics one. No new fifth connection or pooler is
  needed for this candidate.
- [ ] If controlled measurements identify CPU quota as the limiting phase,
  compare a reviewed quota change separately on the same workload. Extra host
  RAM alone does not change a container's CPU allowance.

Use stage 1 evidence to choose a smaller change if connection reuse or worker
isolation is unnecessary. Do not combine a quota increase with the first
control-path comparison and then claim which change fixed it.

## 3. Prove both continuity and fencing offline

- [ ] Saturate the shared executor and optional-read queue while ownership
  continues using its reserved, bounded lane.
- [ ] Delay connection/environment validation, reader admission, ownership SQL
  and close independently; prove phase attribution and total deadline behavior.
- [ ] Cancel a waiting caller while its worker continues; prove no leaked or
  prematurely returned session ticket and no overlapping replacement connection.
- [ ] Test native query cancellation, dropped connection and reconnect failure.
- [ ] Change session UUID, disable collection, expire the lease and change
  generation; stale workers must not write, renew or resurrect themselves.
- [ ] Exercise all three feed writers, dashboard/history reads, calculation,
  archive ACKs and optional Coinbase candle rejection concurrently on native
  PostgreSQL 17. Preserve saved identity/value/provenance and existing budgets.

Deliverable: focused native regressions, existing controller/runtime checks
and an independent code review. Automatic restart after an ambiguous failure
is not part of this repair; fresh admission must be qualified separately.

## 4. Prepare a safe Benchmark adoption

The 12:05–12:09 UTC complete read-only inventory from #265 passed preservation
but took 271.275 seconds. Its actual timing report projects 904.378 seconds of
inventory work alone in normal CD and 542.549 seconds for two recovery scans.
Both exceed the unchanged 600/180-second budgets. Do not dispatch CD from this
result. Raw metadata comparison round trips dominate, followed by repeated
per-origin descriptor scans and full-row outbox hashing. Qualify a single
native ordered metadata cursor and one complete all-origin outbox descriptor
snapshot, keep exact original full-row/page digests and consistent read-only
snapshots, and re-measure before adoption. This is a maintenance-cost finding,
not evidence that those scans caused the earlier ownership deadline.
[Measured costs and unchanged writer state](evidence/benchmark-full-inventory-cost-2026-11-28.json).

The complete-inventory follow-up at 11:25 UTC found that the existing
`raw.events` identity-hash sort also exceeds the unchanged 64 MiB temporary
file cap at the current size. PostgreSQL's bounded log confirms a temp-file
error, not role capacity, RAM exhaustion or the 19-second query deadline.
This occurred before the newly qualified outbox cursor ran. #264 and its
exact Linux CI are complete, but no new live outbox timing or deployment can
be claimed. The generic metadata-hash repair is now part of this adoption
gate, alongside the raw table's actual 437,064 rows and `en_US.utf8` collation.

An actual read-only preflight at 10:48 UTC found another admission blocker:
the existing complete-origin outbox digest on A's 235,755 rows reached
19,000.576 ms and was canceled with SQLSTATE57014. A stayed OFF at epoch 9,
235,755 ACKs, zero pending, and the same last outbox ID. No CD was dispatched;
the preflight stopped before scanning the remaining origins. A separate
controller repair must bound each digest statement while preserving complete
coverage, canonical full-row hashes and a consistent snapshot. The old
98,058-row acceptance does not qualify this larger inventory.

- [ ] Qualify exact source CI, controller/profile compatibility and recovery.
- [ ] Preflight fingerprint cost against the now larger retained A. Bounded
  fingerprint SQL still has growing total work; prove it fits current limits
  before dispatching deployment, rather than relaxing those limits blindly.
- [ ] Preserve retained fingerprints, active-generation identity, saved prefix
  and archive coverage. No deletion or old-PP/production action.
- [ ] Use a qualified preserving handoff if available. Otherwise surface the
  collection interruption of the normal maintenance route before adoption;
  the existing API-only route does not deploy collector-runtime changes.

No blind restart, deployment or guard change is authorized by the evidence
record itself. Follow current user authorization and the qualified route.

## 5. Extend acceptance beyond the previously passing short window

- [ ] Capture a before/after comparison with all three feeds, normal ACK work,
  bounded dashboard polling and repeated identical 500-row history reads.
- [ ] Observe at least four continuous hours, exceeding `.13`'s approximately
  two-hour post-admission lifetime. Keep every failure and sampling gap visible.
- [ ] Require no unexpected OFF/session change, no writes after authority loss,
  ownership checks completing within two seconds, API quote publication within
  five seconds, and the same 500-row page within four seconds under collection.
- [ ] Plot arrivals, verified ACKs, pending count and oldest pending age together;
  require lag to recover after load bursts rather than using average ACK rate
  alone. Report exact event counts and receipt-to-save/archive coverage gaps.
- [ ] Continue to a 24-hour checkpoint if healthy. These are observation gates,
  not a guarantee against every future failure or a new 72-hour rotation claim.
- [ ] Then run the current three-feed release's actual A-to-B dashboard/history
  continuity test under a qualified profile, retaining old A/B. Resume 72-hour
  retirement work only after that separate acceptance.

Grafana should distinguish source stale, private ownership slow, collector OFF,
and archive lag. A last-known-good value must not appear as current health.

## Delivery order

1. Instrumentation and native failure reproductions.
2. Evidence-selected control-path repair and independent review.
3. Qualified Benchmark adoption, four-hour comparison and 24-hour observation.
4. Current-release A/B query/collection continuity, then the deferred roadmap.

Parallel implementation can split native fault fixtures from runtime changes
and dashboard/telemetry verification. One owner retains live Benchmark access
to prevent concurrent probes or deployments from confounding measurements.

## December 1 — Broader failure-path audit

Connection reuse is one repair candidate, not a complete root-cause verdict.
Three parallel reviews examined the ownership reader/SQL, scheduling/shutdown,
and source/control workload boundaries. These findings distinguish the recorded
`.14` failure from other reproducible or code-visible stop paths.

| Candidate cause or failure path | Evidence and limits | Next action |
| --- | --- | --- |
| Connection capacity and setup | Incident recorded 334.640 ms in the branch entered only for ownership capacity retries, 203.287 ms admission and 595.981 ms accumulated connection setup. Local reader contention versus server role/global refusal is not distinguishable from that record. | Adopt the tested persistent private reader with owner priority; exercise mixed status/preferences/renewal and reconnect-capacity faults. |
| Slow ownership SQL or locks | Recorded query phase totaled 85.105 ms. The ownership query is a plain single-origin primary-key read, not an archive scan or row-locking SELECT. Relation locks and transient server waits remain possible, not observed causes. | Test ordinary writer UPDATE versus an exclusive relation lock; keep statement deadlines and exact UUID/lease checks. No ownership index/RPC change is currently justified. |
| CPU quota and event-loop scheduling | Operator had a 0.25-core ceiling and measured throttling/CPU pressure. Its dedicated ownership thread shares that cgroup and Python process. No per-attempt loop-lag profile proves which workload consumed the final delay. | Correlate per-attempt native completion/resumption and cgroup deltas after adoption. If repeated, qualify an operator-only CPU comparison separately from the PostgreSQL memory experiment. |
| Late completion/cancellation | A native worker can outlive its async waiter. Existing code rejects a result delivered after the two-second deadline and retains the physical work ticket until real completion. Existing regressions cover late true results. | Preserve those guards; do not cache ownership or extend authority on a late result. |
| Durable OFF queued behind unrelated work | Two new generated scheduling fixtures reproduce supervisor and OperatorSession OFF callbacks waiting for an occupied default thread pool, although ownership has a dedicated executor. This is a separate shutdown bottleneck, not proof of the `.14` trigger. | Qualify a bounded independent control lane, including physical lifecycle-connection accounting, cancellation and shutdown. A test pass documenting the problem is not a runtime fix. |
| Status endpoint second read | Code review found the explicit-OFF checkpoint read uses a separate lifecycle connection outside the first status read's availability handler. A temporary failure can return HTTP 500; the host monitor holds on that result. The original incident instead logged ownership.timeout. | Prepare a scoped atomic, fresh, read-only writer/checkpoint status query and fault tests. Unknown state never renews or grants authority; actual explicit OFF remains enforced. |
| Feed telemetry coupling | Effective-feed reporting and desired-feed reads execute in the selected-feeds supervisor. Their exceptions can end the aggregate task despite healthy provider connections. | Reproduce reporting-only failure separately from unreadable pause authority. Consider bounded/coalesced reporting with an explicit unknown state; never resume a paused feed from stale preferences. |
| Optional reference persistence coupling | Polymarket reference persistence shares a TaskGroup with its book reader/writer. A reference write exception can cancel the book component. This is not the recorded `.14` ownership failure. | Fault-test reference-only persistence and book continuity before choosing component isolation. Preserve integrity failures and source provenance. |
| Host RAM, swap, restart or AWS capacity exhaustion | Incident had at least 2,704 MiB available, no swap/OOM/restart, healthy AWS status and remaining burst capacity. PostgreSQL's 512 MiB cache churn separately affects the full recovery scan. | Keep the 1 GiB PostgreSQL experiment scoped to recovery. Do not claim it fixes the original ownership timeout or buy more VM capacity without new evidence. |
| Dashboard/history or hosted network | Dashboard/API and archive workers are separate processes; they still share the local database/host. The recorded 500-row query was over an hour before the stop. Ownership reads local PostgreSQL, not Supabase over the Internet. | Test the normal history workload while collecting and measure local DB waits; neither Redis nor a hosted RPC is an established ownership repair. |

The acceptance order remains: qualify current-size recovery, deploy the exact
shared-reader successor, verify preserved and hosted data, then observe the same
session beyond the previous 77-minute failure and across rollovers with normal
history reads. Keep each additional repair independently testable. None of this
audit starts collection, changes quotas or grants deletion authority.

Relevant documented semantics: Docker [CPU quotas](https://docs.docker.com/engine/containers/resource_constraints/),
Psycopg [serialized connection access](https://www.psycopg.org/psycopg3/docs/advanced/async.html),
Python [running-future cancellation](https://docs.python.org/3.12/library/concurrent.futures.html),
and PostgreSQL [wait/statistics evidence](https://www.postgresql.org/docs/17/monitoring-stats.html).

### Independent review and the next controlled experiment

An independent reviewer reported **22/22 passing tests** in a disposable
`preprod` export: 13 ownership tests and nine native shared-reader tests.
The reviewer used an isolated copy and did not touch the Benchmark VM or the
shared checkout. This is the reviewer's result. The four experiments below
remain proposals.

The `.14` incident's 759.531 ms `worker_complete` and 85.105 ms `query`
are cumulative phase measurements across attempts. Neither identifies the
final attempt's native return time, a slow final statement, or a relation
lock. A null event-loop resumption measurement after cancellation means
the observation is missing. It cannot be converted into a zero or a delay.

Run the real supervisor and shared-reader broker against disposable Linux
PostgreSQL 17. Fix the source revision, data, writer session and lease,
sequence and schedule of ownership/status/preference requests, role limits,
container limits and two-second ownership deadline. Start with a warm,
unperturbed control. Replay the identical sequence with one change per run.
Record the attempt count and results, including successful controls between
scenarios. Use a fixed number of attempts, an outer watchdog and bounded
cleanup for the lock holder and load generators.

| Single change | Evidence required for attribution in the fixture |
| --- | --- |
| Hold a conflicting relation lock in a separate fixture transaction. | Sample the ownership backend PID, its actual wait event and blocker. Capture statement duration and SQLSTATE if canceled. Compare with the unlocked control. Release the lock and verify the next fresh read. [PostgreSQL activity and wait events](https://www.postgresql.org/docs/17/monitoring-stats.html#MONITORING-PG-STAT-ACTIVITY-VIEW) · [Client timeouts](https://www.postgresql.org/docs/17/runtime-config-client.html) |
| Delay event-loop delivery only. | Use a synchronization barrier to establish that the native ownership call has returned true, then hold loop delivery past the deadline. Record the native return, loop resumption if observed, and the rejected late result. No source may open or renew on that result. |
| Introduce CPU competition only inside the operator cgroup. | Align attempt timings with deltas in `cpu.stat` and CPU pressure. Record database waits and native duration alongside the scheduling delay. Leave PostgreSQL's working set and limits fixed. [Linux cgroup v2 counters](https://docs.kernel.org/admin-guide/cgroup-v2.html) |
| Apply a bounded PostgreSQL working-set load in a separate run. | Sample PostgreSQL's cgroup `memory.events.local`, `memory.stat` file refaults, memory/I/O pressure, fresh `pg_stat_io` deltas and OS device or cgroup I/O. PostgreSQL reads can be served by the operating-system cache. Device I/O corroborates physical reads. Keep operator load fixed. [PostgreSQL statistics and caching](https://www.postgresql.org/docs/17/monitoring-stats.html) · [Linux pressure-stall accounting](https://docs.kernel.org/accounting/psi.html) |

Use one monotonic host timeline for each attempt's submission, database borrow,
native query start/end, native result and async delivery or cancellation.
Bracket the same intervals with cgroup counter and PSI total deltas. Read
database statistics in fresh snapshots and record sampling gaps, resets and
counter scope. Each completed borrow must return an idle read-only connection
or discard a failed connection and release its physical ticket after cleanup.
Verify the next control can obtain a fresh transaction within the unchanged
role cap. Keep any overlapping or indistinct signatures labeled inconclusive.
A reproducible fixture signature can guide a repair; attributing the historical
timeout still requires corresponding incident evidence.
