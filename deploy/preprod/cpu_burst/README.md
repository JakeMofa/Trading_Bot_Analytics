# Disposable operator CPU burst comparison — inactive qualification tool

This qualification packet does not update Benchmark or production. `qualify.py` defaults
to dry mode. Execution requires root, Linux, `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, no actual Tradebot configuration/state directory, and no caller-selected Docker host/context/config override. The resolved Docker context endpoint must be exactly local `unix:///var/run/docker.sock` or `unix:///run/docker.sock`; checking only an unset environment is insufficient. The daemon must be Linux.
Only randomly named, ownership-labelled generated containers/network/image may
be deleted. There are no external DSN, host, credentials, quota-update or deployment
arguments. Each trial creates a fresh identical PG17 fixture and removes its
anonymous data volume afterward; it never attaches an existing volume.

## Exact workload

Frozen deployed source: `d5e188fa6a637baf8ba795651a8132bf03242fb5`, tracked files
exported under `source/`, SHA256 manifest verified before execution. Same two CPU
IDs, PostgreSQL 1 CPU / 1 GiB / no swap / shared_buffers128MiB / max_connections20 /
work_mem2MiB / temp_file_limit64MiB throughout. Operator96MiB/no swap and only its
quota changes in order .25/.5/.5/.25. Every trial starts with1951 pending fixture
rows, the same UUID/producer lease and exact market metadata.

200 deterministic normalized observations, interleaved Coinbase/Polymarket/
Robinhood, are scheduled as30 quiet10/s,140 burst70/s,30 quiet10/s. Three real
`feed_writer` contexts retain3 physical sockets within the SAME operator6 budget;
every event executes actual `WatchOperatorStore.ingest` transaction/fences. A fresh
ownership reader is checked under the unchanged2s bound during the trace.

Record planned→receipt, receipt→native queue, native→committed tails and catch-up;
require identical logical trace/raw/outbox hashes across all4 trials. Raw IDs, exact decimals, timestamps and payloads are checked against every input. Surrogate outbox IDs can differ across independently scheduled concurrent trials; semantic outbox keys/content are compared, not accidental sequence allocation. No existing IDs are rewritten. Host-side bounded
cgroup samples and exact in-worker trace CPU counter endpoints distinguish setup
from trace. **If trace usage/throttle counters do not establish pressure, report
that the perturbation was not achieved; do not infer that .5 helps.**

This is not actual WS parsing, vendor network, supervisor, archive/ACK, dashboard,
calculation concurrency, wall-clock receipt freshness or Lightsail credit testing.
No real feed or cloud endpoint is contacted. It cannot establish72-hour capacity
or authorize a live quota change. Normalized fixture shapes test persistence,
not venue-contract completeness. The2CPU set is a placement constraint, not a
simulation of Lightsail burst-credit baseline.

## Tested locally

`CPU_BURST_NATIVE=1 ../backend-venv/bin/python -m unittest -v test_harness`
(from this directory) passes9 tests / zero skips in9.612s: real disposable local
PG17 three-source trace (200rows/3retained physical sessions), deterministic trace,
exact source hashes, real-host/non-CI refusal foreign-resource cleanup refusal, remote/default-context and config-override refusal, and normal-exit sampling races versus restart/OOM/unknown failures.
The native smoke substitutes only its fresh local socket and prepared schema;
it does **not** qualify Docker resource limits or Docker bootstrap.
Docker daemon is unavailable on this Mac. No Linux quota result has been run.

## Isolated Linux invocation

Use a separate disposable Ubuntu24.04 job with a finite18-minute job limit; do not
modify existing600s application CI or existing180/300 recovery guards. Copy this
reviewed packet unchanged into the job, with pinned setup-python/checkout actions
if used. The script builds a pinned Python3.12 image with pinned application deps;
PG image is exact17.12 digest. No service credential/environment is passed in.

```
test "$RUNNER_ENVIRONMENT" = github-hosted
sudo env GITHUB_ACTIONS=true RUNNER_ENVIRONMENT="$RUNNER_ENVIRONMENT" python3 qualify.py --execute-disposable-linux --output result.json
python3 summarize.py result.json > summary.json
```

Upload result.json/summary.json with `if: always()`; require completed=true,
cleanup_proven=true, all hashes equal, all fresh owner checks true and under2s,
and no unexpected errors. Failed/unsupported experiments stay failed. Container
creation/build limits and75s per-trial limit remain bounded; no blind retry.
Review per-trace actual CPU and tails before recommending .25/.5 adoption.

## Roadmap acceptance

After the observed.17 burst/credit checkpoint: [ ] execute this disposable paired
CPU experiment; [ ] combine its bounded write-path results with actual full-feed
profiling and credit slope; [ ] qualify an exact Benchmark-only no-restart CPU
profile only if evidence warrants it; [ ] repeat full live freshness/archive/
ownership acceptance before any72-hour claim. Inactive archive100-row experiment
remains a separate factor and must not be activated inside this CPU-only pair.

## Export setup without vendoring source

Keep only harness files plus the31,049-byte source-hashes.json in the experiment
branch. It lists268 tracked source files totalling2,713,922bytes (all `backend/`
plus `deploy/preprod/init.sh`); `source-file-list.txt` is a review convenience.
Use a fresh mode0700 directory under RUNNER_TEMP, copy the reviewed scripts and
manifest, then populate its previously empty `source/` exclusively with:

```
git cat-file -e d5e188fa6a637baf8ba795651a8132bf03242fb5^{commit}
git archive d5e188fa6a637baf8ba795651a8132bf03242fb5 backend deploy/preprod/init.sh | tar -x -C "$RUNNER_TEMP/cpu-burst/source"
```

Resolve/fetch that exact immutable commit through the read-only checkout first
(or use checkout fetch-depth0). Do not copy the operator's working directory,
`.env`, local databases or credentials. Never regenerate the approved manifest
from whatever checkout happens to be current. The harness verifies every listed
file before building. No generated export is committed. Client sampling accepts
an exit race only after a fresh inspect proves the exact same CID, zero restarts,
normal exited/0, no OOM/dead state; unknown/missing/running/restarted remains failure.

## Enforced profile proofs

Every PG sample (including before/after) requires exact CPU quota/period ratio1,
memory.max1GiB and memory.swap.max/current0. Every operator sample plus both
in-worker trace endpoints requires the trial's exact1/4 or1/2CPU ratio,
memory.max96MiB and swap.max/current0. Unlimited/malformed/missing/mismatched
values fail. CID/PID/process-start/cgroup-inode must remain constant; host boot,
MemAvailable and cumulative swap/OOM counters are recorded per case. Host counters
are runner-wide context, not attribution to the experiment. Nine tests include
negative profile cases; no Docker kernel qualification is claimed from Mac tests.
