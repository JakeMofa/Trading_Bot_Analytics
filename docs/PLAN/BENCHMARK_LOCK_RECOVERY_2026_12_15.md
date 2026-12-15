# Benchmark lock recovery and live archive headroom

Entry point: [master checkpoint](INTELLIGENCE_REBUILD_PLAN.md#december-15-2026--finish-lock-fix-and-benchmark-adoption).

## Scope and ownership

Root owns Benchmark operations, source integration and release. Parallel agents
own the producer lock-order regression, archive phase/throughput review, and
independent preservation/deployment review. Production remains unchanged.
Preserve old A/B and all 22 retained generation descriptors; no raw retirement.

## Delivery order

1. Capture native preservation inventory and full generation catalog while OFF.
   Use bounded read-only queries; diagnose failures rather than relaxing bounds.
2. Merge the admission-before-writer-SHARE fix and archive phase evidence after
   exact source CI and normal required integration checks. Use the existing
   controller when its complete bytes still match the installed package.
3. Disarm the old watch, fence the sync worker and perform stock LEAVE. Require
   generated restoration and matching preservation evidence. Publish an unused
   Benchmark version and deploy through the normal preflight/private-runner path.
4. Bind scoped writer/reader proof to the exact accepted release. Authenticate
   hosted readback, verify preservation and fresh production-OFF, then arm the
   authorized Benchmark watch. Verify Polymarket, Coinbase and Robinhood each
   advance saved identities and report provider age separately from receipt age.
5. Align successful source arrivals, verified ACKs, pending count/oldest age,
   page phase timings and resources across rollovers. An OFF drain is insufficient.
   If 50-row pages cannot keep up, qualify the measured limiting phase and repeat
   under collection. Do not bypass the page profile, integrity checks or caps.
6. Update this checkpoint with exact version, CI/CD receipts, observation gaps
   and live results. Keep 72-hour swaps off until archive/retirement capacity passes.

## Evidence and limits

Two actual native PostgreSQL tests distinguish the old lock convoy from the
corrected ordering. Renewal completes with a 200ms lock timeout while queued
producers wait for admission. OFF fences those waiters before any raw insert.
Six existing owner/OFF/transfer/isolation cases also pass. This identifies a
reproducible mechanism, not the unknown historical lock holder. One genuinely
slow admitted write can still delay renewal.

Optional diagnostics measure local preparation, hosted import, hosted readback,
local ACK and post-ACK handling. Numeric page bounds and process CPU are logged;
credentials and payloads are excluded. Generation selection and service sleep
sit outside the measured phase sum. Failed readback retains its original retry
or integrity hold and never becomes an ACK.

The first preservation observer hit its existing 19s statement timeout in a
global catalog aggregate. No host mutation occurred. A per-generation bounded
replacement is under review. No deployment or live success is claimed yet.

## Current deployment blocker

PR310 merged atffbf988 after exact source CI and required merge verification.
The installed stock raw metadata digest fails at FETCH over1,968,158 rows.
A read-only diagnostic failed after68.717s; its19s per-statement and480s total
limits were preserved. Optional per-generation outbox counts were removed from
the private observer; they are not a stock LEAVE requirement. Full protected
outbox payload/ACK inventory remains mandatory. No host mutation or deployment
occurred. Qualify an identical-digest bounded scan at actual volume before
adopting any changed controller. Keep72-hour swaps OFF.

The four-binary-range candidate preserves the original count/digest and native
collation witness, with30 native tests and4 bundle tests passing. Its one real
raw pass took96.426s, but a complete-inventory attempt and a repeat raw probe
still failed the19s statement bound. Thus it is not runtime-qualified.

The repeat measured9.38GB physical reads in92.177s,35,930 PG cgroup memory-max
events and noOOM/swap. PG was capped at1GiB while host available memory exceeded
2.6GiB. Lightsail burst capacity was99.5%. Investigate a reversible OFF-only
memory/cache comparison using reviewed identity, no-restart and rollback checks.
These measurements concern preservation scans, not the historical collector stop.
At that checkpoint no quota/profile change or new deployment had occurred.

## Reversible memory comparison

The authorized OFF-only comparison is complete. With PostgreSQL temporarily
allowed2.5GiB, the identical1,968,158-row raw digest completed in81.910s.
The four first FETCH times were18.044,13.855,13.359 and15.101s against the
unchanged19s bound. No new memory-max event orOOM occurred. The same process
was retained and the original1GiB quota was safely restored after targeted
reclaim. This does not qualify the complete inventory or permanent profile.

Before the experiment, Docker declared no swap but the scope manager/kernel
allowed it. Swap usage was zero. A reviewed exact-scope repair set both policies
to zero without changing RAM, CPU, PID, application or database records. The
historical reset mechanism is unproven. Next: measure the full inventory with
the same reversible engine, then qualify recovery and supported resource
adoption before deployment. Collection and archive worker remain OFF; old A/B
and all22 retained catalog descriptors remain protected.
