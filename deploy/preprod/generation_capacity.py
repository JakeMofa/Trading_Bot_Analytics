"""Pure A/B capacity arithmetic; projections never authorize collection or removal.

Byte counts are physical growth or separately measured archive payload bytes.
ACK rates cannot substitute for either. No I/O, credentials or runtime settings.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from math import ceil
import re

GIB = 1024**3
MICROSECONDS = 1_000_000
CONTROLLER_TABLE_CAP = 64 * 1024**2 // 32
INVENTORY_TABLES = frozenset({
    'raw.events', 'ops.outbox', 'archive.generated_outbox_storage',
    'core.markets', 'core.candles', 'core.current_prices', 'core.protected_evidence',
    'core.feature_snapshots', 'core.snapshot_evidence', 'core.predictions', 'core.outcomes',
})
METADATA_CAPPED_TABLES = INVENTORY_TABLES - {'ops.outbox'}
PHASES = frozenset({'local_prepare', 'upload_wire', 'local_readback', 'readback_wire', 'verify_decoded'})


def natural(value, name, *, positive=False):
    if type(value) is not int or value < int(positive):
        raise ValueError(name + ' must be an exact ' + ('positive' if positive else 'nonnegative') + ' integer')
    return value


def mapping(value, name):
    if not isinstance(value, Mapping):
        raise ValueError(name + ' must be a mapping')
    result = dict(value)
    if any(not isinstance(k, str) or not re.fullmatch(r'[a-z_]+\.[a-z_]+', k) for k in result):
        raise ValueError(name + ' needs schema.table names')
    for key, n in result.items():
        natural(n, name + '.' + key)
    return result


def rational(value):
    value = Fraction(value)
    return {'numerator': value.numerator, 'denominator': value.denominator}


def decimal(value):
    value = Fraction(value)
    with localcontext() as context:
        context.prec = 40
        return format(Decimal(value.numerator) / Decimal(value.denominator), '.6f')


@dataclass(frozen=True)
class GrowthSample:
    elapsed_microseconds: int
    raw_relation_bytes_grown: int
    shared_relation_bytes_grown: dict[str, int]
    database_bytes_grown: int
    filesystem_used_bytes_grown: int

    def validate(self):
        natural(self.elapsed_microseconds, 'elapsed_microseconds', positive=True)
        natural(self.raw_relation_bytes_grown, 'raw_relation_bytes_grown', positive=True)
        natural(self.database_bytes_grown, 'database_bytes_grown')
        natural(self.filesystem_used_bytes_grown, 'filesystem_used_bytes_grown')
        shared = mapping(self.shared_relation_bytes_grown, 'shared_relation_bytes_grown')
        if any(k != 'ops.outbox' and not k.startswith('core.') for k in shared):
            raise ValueError('shared relations must be ops.outbox or core tables')
        return shared


@dataclass(frozen=True)
class TableGrowth:
    table: str
    current_rows: int
    rows_grown: int

    def validate(self):
        mapping({self.table: self.current_rows}, 'inventory_rows')
        natural(self.rows_grown, 'rows_grown')


@dataclass(frozen=True)
class ByteTiming:
    """One measured phase, in its explicit byte domain, never ACK records/s."""
    phase: str
    bytes_completed: int
    elapsed_microseconds: int
    byte_domain: str

    def validate(self):
        expected = {'local_prepare': 'local_payload_bytes', 'upload_wire': 'wire_bytes',
                    'local_readback': 'local_payload_bytes', 'readback_wire': 'wire_bytes', 'verify_decoded': 'decoded_bytes'}
        if self.phase not in expected or self.byte_domain != expected[self.phase]:
            raise ValueError('phase needs its measured byte domain; record/ACK rates are unsupported')
        natural(self.bytes_completed, 'bytes_completed', positive=True)
        natural(self.elapsed_microseconds, 'elapsed_microseconds', positive=True)


@dataclass(frozen=True)
class ArchiveWorkload:
    """Explicit outgoing-generation payload bounds; never inferred from disk size."""
    local_payload_bytes: int
    upload_wire_bytes: int
    local_readback_bytes: int
    readback_wire_bytes: int
    verify_decoded_bytes: int
    verification_accounted_bytes: int
    verification_requests: int

    def validate(self):
        for key, n in vars(self).items():
            natural(n, key, positive=True)


def assess(growth, *, window_seconds, filesystem_available_bytes, reserve_bytes,
           inventory_tables=(), archive_workload=None, phase_timings=(),
           verification_deadline_seconds=None, verification_byte_limit=None,
           verification_request_limit=None, overhead_allowance_seconds=0,
           headroom_allowance_bytes=0, partition_drop_microseconds=None):
    """Return conservative two-slot arithmetic, not a live qualification gate.

    Available space ALREADY includes retained A/B and shared history; do not
    subtract those allocations again. No DROP credit is taken before two new
    full windows overlap. Only a raw partition DROP earns raw-relation credit;
    shared/out-of-database growth remains. Shrinking samples are unsupported.
    Phase times are a serial arithmetic estimate: not a measured end-to-end
    ETA, and not a claim about overlapping network/driver/verification work.
    """
    shared = growth.validate()
    for key, n in (('window_seconds', window_seconds), ('filesystem_available_bytes', filesystem_available_bytes),
                   ('reserve_bytes', reserve_bytes), ('overhead_allowance_seconds', overhead_allowance_seconds),
                   ('headroom_allowance_bytes', headroom_allowance_bytes)):
        natural(n, key, positive=key == 'window_seconds')
    duration = window_seconds * MICROSECONDS
    scale = Fraction(duration, growth.elapsed_microseconds)
    raw = ceil(growth.raw_relation_bytes_grown * scale)
    measured_shared = sum(shared.values())
    # Do not let shrinkage elsewhere erase measured shared-table growth.
    nonraw = max(measured_shared, growth.database_bytes_grown - growth.raw_relation_bytes_grown, 0)
    outside_database = max(0, growth.filesystem_used_bytes_grown - growth.database_bytes_grown)
    persistent = ceil(nonraw * scale)
    external = ceil(outside_database * scale)
    peak_additional = 2 * (raw + persistent + external) + headroom_allowance_bytes
    margin = filesystem_available_bytes - reserve_bytes - peak_additional
    holds = []
    if margin < 0:
        holds.append('two_slot_headroom_insufficient')
    inventory = []
    names = set()
    for table in inventory_tables:
        table.validate()
        if table.table not in INVENTORY_TABLES or table.table in names:
            raise ValueError('unknown or duplicate controller inventory table')
        names.add(table.table)
        peak_rows = table.current_rows + ceil(table.rows_grown * scale * 2)
        cap = CONTROLLER_TABLE_CAP if table.table in METADATA_CAPPED_TABLES else None
        row_margin = None if cap is None else cap - peak_rows
        inventory.append(dict(table=table.table, current_rows=table.current_rows,
                              projected_peak_rows_before_removal=peak_rows,
                              cap_rows=cap, margin_rows=row_margin))
        if row_margin is not None and row_margin < 0:
            holds.append('controller_inventory_cap:' + table.table)
    missing_tables = sorted(INVENTORY_TABLES - names)
    if missing_tables:
        holds.append('controller_inventory_measurements_incomplete')
    if partition_drop_microseconds is not None:
        natural(partition_drop_microseconds, 'partition_drop_microseconds', positive=True)
    transfer = None
    if archive_workload is None:
        holds.append('archive_payload_byte_bounds_missing')
    else:
        archive_workload.validate()
        quantities = {'local_prepare': archive_workload.local_payload_bytes,
                      'upload_wire': archive_workload.upload_wire_bytes,
                      'local_readback': archive_workload.local_readback_bytes,
                      'readback_wire': archive_workload.readback_wire_bytes,
                      'verify_decoded': archive_workload.verify_decoded_bytes}
        times = {}
        for sample in phase_timings:
            sample.validate()
            if sample.phase in times:
                raise ValueError('duplicate phase timing')
            usec = Fraction(quantities[sample.phase] * sample.elapsed_microseconds, sample.bytes_completed)
            times[sample.phase] = dict(required_bytes=quantities[sample.phase],
                measured_bytes_per_second=rational(Fraction(sample.bytes_completed * MICROSECONDS, sample.elapsed_microseconds)),
                estimated_microseconds=ceil(usec),
                required_bytes_per_second_to_finish_in_next_window=rational(Fraction(quantities[sample.phase], window_seconds)))
        missing = sorted(PHASES - times.keys())
        if missing:
            holds.append('byte_throughput_measurements_incomplete')
        estimated_us = None if missing else sum(x['estimated_microseconds'] for x in times.values()) + overhead_allowance_seconds * MICROSECONDS
        if estimated_us is not None and estimated_us >= duration:
            holds.append('archive_serial_estimate_exhausts_successor_window')
        for key, n in (('verification_deadline_seconds', verification_deadline_seconds),
                       ('verification_byte_limit', verification_byte_limit),
                       ('verification_request_limit', verification_request_limit)):
            if n is not None:
                natural(n, key, positive=True)
        if None in (verification_deadline_seconds, verification_byte_limit, verification_request_limit):
            holds.append('verification_envelope_missing')
        else:
            # These are explicit payload/operation bytes, not on-disk relation bytes.
            if archive_workload.verification_accounted_bytes > verification_byte_limit:
                holds.append('verification_byte_limit_exceeded')
            if archive_workload.verification_requests > verification_request_limit:
                holds.append('verification_request_limit_exceeded')
            verify_us = (times.get('local_readback', {}).get('estimated_microseconds', 0) +
                         times.get('readback_wire', {}).get('estimated_microseconds', 0) +
                         times.get('verify_decoded', {}).get('estimated_microseconds', 0))
            if not missing and verify_us >= verification_deadline_seconds * MICROSECONDS:
                holds.append('verification_time_estimate_exhausts_deadline')
        if partition_drop_microseconds is None:
            holds.append('representative_partition_drop_measurement_missing')
        pipeline_us = None if estimated_us is None or partition_drop_microseconds is None else estimated_us + partition_drop_microseconds
        if pipeline_us is not None and pipeline_us >= duration:
            holds.append('archive_and_drop_estimate_exhausts_successor_window')
        transfer = dict(phases=times, missing_phases=missing,
            serial_estimated_microseconds=estimated_us,
            archive_only_window_margin_microseconds=None if estimated_us is None else duration-estimated_us,
            measured_partition_drop_microseconds=partition_drop_microseconds,
            serial_archive_and_drop_estimated_microseconds=pipeline_us,
            successor_window_margin_microseconds=None if pipeline_us is None else duration-pipeline_us,
            overhead_allowance_seconds=overhead_allowance_seconds,
            estimate_is_measured_end_to_end=False)
    # A pure arithmetic planner cannot authenticate/reproduce a representative
    # full test, issue authority or replace the separately reviewed safety gate.
    holds.append('representative_end_to_end_archive_readback_removal_replay_unqualified')
    return dict(status='PROJECTION_ONLY', qualified_for_72h=False, admission=False, retirement_authorized=False,
        units=dict(bytes='bytes', gib='2^30 bytes', time='seconds or explicitly microseconds', throughput='measured bytes/s, never ACK records/s'),
        window_seconds=window_seconds, overlap_slots=2,
        capacity=dict(available_bytes=filesystem_available_bytes, reserve_bytes=reserve_bytes,
            explicit_headroom_allowance_bytes=headroom_allowance_bytes,
            raw_relation_growth_bytes_per_window=raw, shared_and_other_database_growth_bytes_per_window=persistent,
            non_database_filesystem_growth_bytes_per_window=external,
            measured_shared_growth_bytes_per_window={k:ceil(v*scale) for k,v in shared.items()},
            required_additional_peak_bytes_before_any_drop=peak_additional,
            required_available_bytes_including_reserve=reserve_bytes+peak_additional,
            headroom_margin_bytes=margin, raw_only_drop_credit_bytes=raw,
            projected_additional_bytes_after_one_raw_drop=peak_additional-raw,
            observed_database_growth_gib_per_hour=decimal(Fraction(growth.database_bytes_grown * 3600 * MICROSECONDS, growth.elapsed_microseconds * GIB)),
            measurement_discrepancy_bytes=growth.database_bytes_grown-growth.raw_relation_bytes_grown-measured_shared),
        controller_inventory=sorted(inventory, key=lambda x:x['table']),
        controller_inventory_missing_tables=missing_tables, archive=transfer, holds=holds,
        required_end_to_end_evidence=['representative generation byte/row distribution and input hashes',
            'same-VM successor keeps collecting during upload/full independent readback',
            'timeouts/retries/resume preserve exact immutable receipts and payloads',
            'authorized exact raw-partition removal and post-removal archived replay',
            'fresh successor quotes plus next A/B transition and bounded history queries'],
        limitations=['Constant-rate projection from the supplied interval, not a 72h acceptance.',
            'Physical relation sizes include indexes/TOAST/freepages; wire and decoded bytes require separate measurements.',
            'Available space already accounts for existing retained data; no implicit shared-table cleanup or early DROP credit.',
            'Two-slot peak covers two new windows only; shared history keeps growing across later rotations unless separately qualified cleanup exists.',
            'Two-slot peak excludes extra scratch/retry/WAL/log bursts beyond the supplied headroom allowance.',
            'Wire bytes mean separately measured encoded payload bytes; runtime verification accounted bytes/requests are separate inputs.',
            'Serial phase estimate is not an actual end-to-end archive/delete duration; a DROP operation is not a bytes/s transfer.',
            'The metadata row cap does not apply to the separate ops.outbox page stream; every table still requires full runtime-budget qualification.'])
