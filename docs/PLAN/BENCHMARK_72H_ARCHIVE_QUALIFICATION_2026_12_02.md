# Safe 72-hour Benchmark A/B cycle

Entry point: [master plan](INTELLIGENCE_REBUILD_PLAN.md). The user authorized
parallel implementation on December 2, with the collector left running and old
A/B intact. This is the current work order after the `.20` renewal recovery.

## Current state and preservation

Installed `.20`/`0d22323f` is collecting on the existing watch B/epoch17.
The December 2 **10:02 p.m. Central** check (December 3 04:02 UTC) showed a valid
lease, all three feeds fresh, 1,150,862 verified structured ACKs and42 pending.
Old A, B and20 older generations are protected. Production is unchanged.
This work makes no live changes to storage, billing, roles, quotas or collection.

The current watch supports structured Supabase sync. It **does not support**
raw Storage archive or watch-origin partition retirement. The enumerated
trial01–07 SQL retirement authority does not extend to Benchmark. Acknowledged
structured data does not prove raw object coverage. Prior small A/B trials do
not qualify this run or a72-hour volume.

## Parallel implementation checkpoint

- [x] Exact installed-source scope review: raw Storage/profile guards, retirement
  origin allowlist, occupied-slot behavior and physical storage domains.
- [x] New pure [capacity model](../../deploy/preprod/generation_capacity.py):
  raw/shared/filesystem growth, two-slot overlap, existing10GiB reserve,
  per-table controller inventory and measured byte-phase envelopes. Projections
  always return unqualified; ACK rates cannot substitute for MiB/s.
- [x] New [read-only manifest pager](../../backend/postgres/sealed_manifest_reader.py):
  at most128 returned descriptors per page; exact seal and descriptors share one
  SQL snapshot. SQL caps variable fields. A260-object native test returns
  128/128/4 descriptors and rejects altered seals and oversized metadata.
- [x] New generated-only [resumable raw-v1 proof tool](../../deploy/preprod/raw_manifest_progress.py):
  stock gzip/decimal/JSON bytes, exact manifest-set seal, authenticated-adapter
  identity/version inputs, signed durable cursor and compare-and-swap advance.
  A129-object/64,500-row fixture resumed from29,000 rows after interrupted read.
  Neither a checkpoint nor terminal completion grants deletion authority.
- [x] Disabled-by-default [version-pinned Storage reader](../../backend/postgres/versioned_storage_reader.py):
  fixed candidate bucket/project/origin, explicit version for info and GET, exact
  bytes/SHA, bounded raw streaming and asynchronous4s/request20s operation clocks.
  Separate publishable key and scoped reader-token sanity checks; the provider
  still authenticates signatures. Mock and owned-loopback tests are not live auth.
- [x] New [cycle planning scope](../../backend/postgres/rotation_scope.py): literal
  candidate `pp-live-pp-benchmark-cycle-01`, authenticated protected-registry
  input contract,22 protected IDs, exact new lineage, successor lease/epoch and
  attached partitions. Login and effective role must both be the reader.
  Positive results still return `admission=false`, `retirement=false`.
- [ ] Complete exact source/integration CI and normal scoped PR review.
- [ ] Provision/verify bounded Supabase disk capacity after explicit cost approval.
- [ ] Implement and qualify the genuine hosted object/version/policy adapter,
  scalable bounded catalog assembly and exact new-origin raw archive service.
- [ ] Qualify shared outbox/core payload retention and archive-only replay.
- [ ] Qualify exact-target SQL finalization and protected-history refusal.
- [ ] Qualify collection-preserving adoption, then actual complete A→B→fresh A.
- [ ] Run representative72-hour growth/recovery and eventual72-hour live legs.

These new modules are unimported qualification tools. Existing live profiles,
timeouts, role grants and controllers are unchanged. Passing generated fixtures
does not activate cloud behavior or qualify a72-hour run.

The three new native suites passed13/13 both standalone and on one shared
CI-style restricted foundation, with zero skips. Capacity tests passed14/14;
version-pinned HTTP reader tests passed16/16, including real local cancellation.
[Exact file hashes, scenarios and limitations](evidence/benchmark-72h-offline-qualification-2026-12-02.json).

## Storage proposal and measured limits

Live Supabase inspection found Pro/Micro,12GB provisioned disk,8GB included and
the organization spend cap **enabled**. The UI warns that provisioned disk is
above allowance. SQL remains read/write. UI also reports a disk-modification
cooldown; recheck it before any resize. No billing setting has changed.

Hosted database measurements:

| UTC December 3 | Database bytes |
| --- | ---: |
| 02:57:24.061357 | 7,304,582,835 |
| 04:02:21.669490 | 7,701,624,499 |

That65-minute interval is about0.342GiB/hour. Constant-rate arithmetic gives
about31.8GiB of database data after **another**72h, before WAL/system/headroom.
It is not a capacity guarantee, and simultaneous future production ingest is
not included. A64GB provisioned-disk proposal provides more room than32GB.
At the published $0.125 per additional GB/month,64GB versus8GB included is
about **$7/month additional disk**, prorated. Removing the organization spend
cap also permits **other metered overages**; $7 is not a total bill ceiling.
This financial change requires a concrete user decision before applying it.
[Pricing](https://supabase.com/pricing) ·
[Cost control](https://supabase.com/docs/guides/platform/cost-control).

The actual49.98-minute local growth sample gives a conservative no-early-drop
peak for two additional full72h windows of about57.3GiB. Keeping the existing
10GiB reserve needs about67.3GiB free, versus64.8GiB measured at that checkpoint:
**about2.5GiB short**, before extra scratch/retry/WAL bursts. These figures are
historical projections, not current free-space telemetry or an instruction to
resize the VM. Archive completion before a full second window can reduce the
overlap, but that completion time has not been measured at scale.

Dropping a raw partition reclaims only that partition and its indexes/TOAST.
It does **not** purge shared outbox, predictions, protected evidence or other
history. Their retention must preserve referenced deterministic inputs and
prove exact hosted replay before local payload cleanup. No generic DELETE or
VACUUM FULL is authorized as a shortcut.

[Capacity arithmetic, inputs and missing measurements](evidence/benchmark-72h-capacity-planning-2026-12-02.json).

## Confirmed provider feature; not yet activated

Supabase's [object versioning guide](https://supabase.com/docs/guides/storage/buckets/object-versioning)
(updated November25) documents version IDs and explicit version reads. This is
**public alpha**, not S3 Object Lock. Read-only project metadata confirms the
supporting columns exist, but the existing private`market-raw` bucket has
`versioning_status=DISABLED`. No bucket flag or policy changed. Use a separately
qualified private bucket for the proposed series; do not enable or migrate the
old archive bucket as an incidental side effect.

Pinned [official client source](https://github.com/supabase/supabase-js/blob/4804bc062079f6e39e867beb63820ad8a6257bcf/packages/core/storage-js/src/packages/StorageFileApi.ts#L909)
and [server route](https://github.com/supabase/storage/blob/249d612fa6bfc050d5de4345b26d835ad7e62e56/src/http/routes/object/getObject.ts#L63)
confirm authenticated REST info/download with `?versionId=...`; the S3 protocol
has no version-read semantics. An authenticated version ID plus SHA proves a
specific body read, **not** permanent availability or permission to delete local
records. Explicit version deletion and lifecycle cleanup remain possible. RLS
must allow the intended reader to read noncurrent versions in its exact scope;
ordinary writer/reader roles must not acquire permanent-delete rights. Existing
alpha availability, policy stability and actual replacement/delete-marker reads
still need a hosted qualification and post-removal replay.

## Required runtime work and acceptance gates

1. **New series, protected old data.** A non-retired generation holds its
   `(origin,slot)` unique slot. A new series is necessary if old A/B must remain
   unchanged. Bind a real authenticated22-generation registry to the future
   source/nonce/anchor. Do not rename, retire or reuse old watch A/B.
2. **Independent cloud scope.** Dedicated exact-origin object-prefix INSERT/GET
   and structured writer/reader grants; reject cross-origin, overwrite and
   delete attempts. Real provider object revision and access-policy semantics
   must be tested. Generated version/policy attestations are only fixtures.
3. **Bounded resumable work.** The stock catalog caps at128 objects and final
   full readback at192 requests/128MiB/240s. Do not silently lift those live caps.
   Separate bounded invocations from total-generation progress, authenticate
   each resume and fully compare canonical raw and structured bytes. Catalog
   compilation itself needs an aggregate budget and trustworthy sealed source.
4. **Measure actual bytes and recovery.** Measure local fetch/encoding,
   compressed upload, independent GET/decode/compare, structured readback,
   checkpoint durability and finalization separately under successor load.
   Test interruption, duplicate/replayed/expired/altered receipts and policy
   changes. Report wire and decoded bytes, p50/p95 and end-to-end duration.
5. **Safe deletion transaction.** Fresh independent complete readback, real
   archive mutation guarantees, exact target/successor/source/policy, active
   reader/reference fences and a current single-use permit remain necessary.
   Test the actual partition DROP separately on disposable PG, with successor
   quotes continuing and old protected partitions untouched. The current5ms
   lock refusal must not be replaced by an unbounded wait behind readers.
6. **Bound shared state and custody.** Local outbox/core retention and protected
   calculations need exact archive-only query parity. Controller metadata
   inventory is capped at2,097,152 rows on its metadata path; the separate
   `ops.outbox` stream has no such cardinality cap but still has a finite
   deadline. Both need representative growth proof. Full counts/hashing under
   writer locks must not cause lease/ownership misses during rollover.
7. **Adoption without interrupting the current collector.** Normal CD fences
   application services; API-only adoption does not update the collector or
   schema. No no-gap switch to a new origin is qualified. Build/test an exact
   handoff with OFF precedence, single writer, unchanged retained custody and
   retry/rollback behavior before any live operation. Do not restart or re-arm
   the current watch under a different origin as an improvised substitute.

Stop point before live rotation: storage policy resolved, actual hosted archive
proof, bounded shared state and representative recovery, exact reviewed new
series admission and finalizer, and a qualified adoption route. Until then,
leave the existing collector running and preserve all retained generations.
