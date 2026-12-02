# Benchmark PostgreSQL memory profile

The default remains exactly 512 MiB. The named `benchmark-pg-1g-v1` profile
selects exactly 1 GiB with no swap, only on the authenticated 4 GB Benchmark
host and the existing PostgreSQL container/volume. Selection is not an
interval accepting both quotas. A malformed or changing receipt holds the action.

The root-owned `/etc/tradebot/benchmark-pg-memory.json` has exactly seven fields:
version, profile_id, instance, postgres_id, postgres_volume, memory_bytes and
memory_swap_bytes. Its file is regular, single-link and mode 0600. The controller
freezes its identity for each action and checks it before/after Compose calls.
It derives only the two memory fields into a protected staging overlay, outside
the immutable release source. Older source directories need no modification.
Default PP, production and first foundation provisioning remain at 512 MiB.

## Applying a qualified profile

Complete exact-source native Linux CI and publish/verify the release and
controller bundle first. The actual 1 GiB CI case uses only a disposable generated
fixture, real Docker/PostgreSQL, unchanged process/data and full readback. That
does not establish current-size Benchmark recovery or authorize live collection.

Keep all writers OFF, the old live profile restored and worker/permit authorities
absent. Capture fresh complete fingerprints of all 20 retained generations and
current A through the serialized physical reader. Stage its root-private
preservation projection; do not reconstruct it from historical counts alone.
The migration checks its content digest and 15-minute age, actual source,
epoch, catalog, ACK/high-water and global OFF again. Required available host RAM
is at least 1.5 GiB before the quota increase.

Run `benchmark_pg_memory_migrate` from the exact reviewed candidate bundle through
the privileged operator route. Its default is dry. The explicit `--apply`
requires `--preservation` and a separately supplied `--sha256`. It raises only
the existing container's memory and total-memory-plus-swap limits in place.
It neither recreates PostgreSQL nor changes SQL settings, CPU, schema, grants,
credentials, network bindings or collection state. Existing container/process,
boot/cgroup, command, mounts, postmaster and durability must match afterward.
Only then is the exact profile receipt published.

An exclusive attempt file precedes Docker mutation. A partial operation stays
held for reconciliation; do not retry it blindly, remove its evidence or force
a shrink. A populated 1 GiB cgroup can OOM during an unsafe shrink even when
writers are OFF. Reclaim/rollback or a controlled restart needs its own qualified
preservation procedure. Expiry is not permission to shrink automatically.

## Remaining actual acceptance

After migration, use the qualified candidate's exact 1 GiB verifier and the
same complete data fingerprints. Measure full recovery with the real fence,
both independent proofs, anchor and cleanup under the unchanged 180 s budget.
Do not reuse a 512 MiB acceptance or declare the experiment a CD pass. Normal
generated CD, preserved-data comparison, authenticated hosted history readback
and fresh production-OFF evidence still precede live admission. After ON, verify
all three feeds, saved/archived identities and the pinned real 500-row query.

Current A has already aged past 72 hours while OFF. Admission may legitimately
move its writer to B; retain A and bind measurements to the actual current
generation rather than resetting dates or requiring A to remain active.

See the [current master roadmap](../../docs/PLAN/INTELLIGENCE_REBUILD_PLAN.md)
and [ownership repair plan](../../docs/PLAN/OWNERSHIP_TIMEOUT_RECOVERY_2026-11-28.md).
