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

The complete-inventory comparison then completed all nine ordinary metadata
tables, including the exact raw digest in78.481s. Its first outbox manifest
FETCH failed after19.584s; the trace identifies that statement, not full-row
payload hashing. Total inventory work101.539s. The experiment safely restored
1GiB with zeroOOM. Next: inspect the manifest query plan and qualify bounded
manifest construction while preserving the same snapshot and payload/ACK
digest contract. Do not repeat the failing global aggregate or raise its bound.

The accepted EXPLAIN-only observation showed a sequential scan and blocking
aggregate/sort; it estimated2,180,583 aggregate groups and2,180,584 sorted
descriptors. This is not an actual-spill measurement. A prior diagnostic had a
JSON framing error and produced no accepted plan; the corrected whole-document
reader was tested on native PostgreSQL before this observation.

The replacement uses two narrow primary-key keyset passes of at most4096rows
in the same read-only snapshot. It validates every origin before full-row
hashing and retains only per-origin state, one bounded chunk/current bucket and
four hash pages. Full native composite hashes and the final per-origin fold
are unchanged. Six protocol/five owned PG17 tests pass, including235,755 wide
rows. Independent26,456-row parity passed in three time zones, along with late
unknown-origin refusal and concurrent-snapshot behavior. Actual retained-volume
qualification is still required. The measured298,615-byte controller requires
a finite292KiB expanded contract; compressed256KiB,19 exact members and digest
checks remain. This package-size update changes no runtime clock or data limit.

## Complete retained-volume result and recovery budget

The combined candidate completed all11 table inventories and15 allowed outbox
origins in312.973s. Raw remained the exact1,968,158-row digest (81.002s).
Outbox took226.976s for2,166,680rows. Its two narrow passes observed identical
row counts; manifest header maximum0.460s, full-row hash request maximum1.361s.
Watch history had1,840,513rows and zero pending. The same PG process safely
returned to1GiB with noOOM. This is one complete inventory, not recovery proof.

Two equivalent scans alone project625.945s, so the existing480s recovery cannot
fit current data. The reviewed Benchmark-only candidate selects900s recovery,
qualified at720s, with1800s work. SSH2730s=1800+900+30;48min job
leaves150s outside transport. Legacy600/180, SQL19s, memory/temp and ownership
guards remain unchanged. The real paired core and independent prior-runtime
restoration must each pass their qualification target before installation.
The private OFF-only adoption preparation budget is300s (the full ACK capture
alone measured226.976s); its outer lease must include every actual stage and
rollback reserve. No time is borrowed from a different recovery case.

Old207 has completed its normal LEAVE using its original480s profile:
PP_GENERATED_RESTORED, no PG recreation and collector/cloud/retirementOFF.
Its exact root journal bytes/hash are captured. Acquire a fresh generated-state
PRE under the qualified staged2.5GiB lease; do not relabel the pre-LEAVE scan.
Successor publication, actual recovery/resource adoption, CD and live ACK
headroom are still outstanding.

The normal deployment work path performs three full inventories plus a fresh
ACK snapshot: measured components alone project1,165.894s. The former1200s
work cap leaves only34.106s for source/build/start/smoke. The final Benchmark
work bound is therefore1800s, with900s recovery and2730s SSH/48min job; it
retains150s outside transport. No child, SQL, role, byte or lease bound changes.

A named100-row watch-worker ceiling is implemented and tested, leaving50 as
the default. Only the exact Benchmark watch structured profile can opt in; the
root-owned worker receipt and actual environment must match. Existing256KiB
logical-page/request and all readback/barrier guards remain. Five profile tests,
six backend/native integrity tests pass. Foundation discovery is green:465
cases, with25 native/environment skips in the agent run and33 in the root
run; those native paths were also tested separately. The final
299,690-byte package fits a finite296KiB expanded contract; compressed256KiB
and19 exact members remain. Start the controlled canary while collection is
OFF, then measure actual page rows/bytes, verified ACKs and backlog under all
three feeds. A100 ceiling does not promise100 actual rows; no live throughput
result or causal50/100 comparison has been claimed.
