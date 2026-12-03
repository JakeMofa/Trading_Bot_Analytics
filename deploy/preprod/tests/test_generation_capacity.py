"""Capacity arithmetic must never become archive/removal authority."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generation_capacity import (ArchiveWorkload, ByteTiming, CONTROLLER_TABLE_CAP,
    GIB, GrowthSample, INVENTORY_TABLES, TableGrowth, assess)


class CapacityTests(unittest.TestCase):
    def sample(self, **updates):
        values = dict(elapsed_microseconds=1_000_000, raw_relation_bytes_grown=10,
            shared_relation_bytes_grown={'ops.outbox': 5, 'core.protected_evidence': 2},
            database_bytes_grown=20, filesystem_used_bytes_grown=22)
        values.update(updates)
        return GrowthSample(**values)

    def report(self, **updates):
        values = dict(window_seconds=10, filesystem_available_bytes=600, reserve_bytes=100)
        values.update(updates)
        return assess(self.sample(), **values)

    def tables(self):
        return [TableGrowth(name, 100, 0) for name in sorted(INVENTORY_TABLES)]

    def archive(self, **updates):
        values = dict(local_payload_bytes=10, upload_wire_bytes=20, local_readback_bytes=30,
            readback_wire_bytes=40, verify_decoded_bytes=50,
            verification_accounted_bytes=200, verification_requests=5)
        values.update(updates)
        return ArchiveWorkload(**values)

    def timings(self):
        return [ByteTiming(phase, n, 100_000, domain) for phase, n, domain in (
            ('local_prepare',10,'local_payload_bytes'), ('upload_wire',20,'wire_bytes'),
            ('local_readback',30,'local_payload_bytes'), ('readback_wire',40,'wire_bytes'),
            ('verify_decoded',50,'decoded_bytes'))]

    def complete(self, **updates):
        values = dict(inventory_tables=self.tables(), archive_workload=self.archive(),
            phase_timings=self.timings(), verification_deadline_seconds=1,
            verification_byte_limit=200, verification_request_limit=5,
            partition_drop_microseconds=25_000, overhead_allowance_seconds=1)
        values.update(updates)
        return self.report(**values)

    def test_two_slots_include_persistent_growth_and_reserve_without_double_count(self):
        c = self.report()['capacity']
        self.assertEqual((c['raw_relation_growth_bytes_per_window'],
            c['shared_and_other_database_growth_bytes_per_window'],
            c['non_database_filesystem_growth_bytes_per_window']), (100,100,20))
        self.assertEqual(c['required_additional_peak_bytes_before_any_drop'],440)
        self.assertEqual(c['headroom_margin_bytes'],60)
        self.assertEqual(c['projected_additional_bytes_after_one_raw_drop'],340)
        self.assertEqual(c['measured_shared_growth_bytes_per_window']['ops.outbox'],50)

    def test_headroom_exact_boundary_and_one_byte_short(self):
        self.assertEqual(self.report(headroom_allowance_bytes=60)['capacity']['headroom_margin_bytes'],0)
        self.assertIn('two_slot_headroom_insufficient',self.report(headroom_allowance_bytes=61)['holds'])
        self.assertIn('two_slot_headroom_insufficient',self.report(filesystem_available_bytes=400)['holds'])

    def test_shrinking_elsewhere_cannot_erase_measured_shared_growth(self):
        r=assess(self.sample(shared_relation_bytes_grown={'ops.outbox':20},
            database_bytes_grown=15,filesystem_used_bytes_grown=15),
            window_seconds=10,filesystem_available_bytes=1000,reserve_bytes=0)
        self.assertEqual(r['capacity']['required_additional_peak_bytes_before_any_drop'],600)
        self.assertEqual(r['capacity']['measurement_discrepancy_bytes'],-15)

    def test_inventory_is_global_two_window_peak_not_page_limit(self):
        tables=self.tables()
        tables=[t for t in tables if t.table!='raw.events']
        tables.append(TableGrowth('raw.events',CONTROLLER_TABLE_CAP-19,1))
        r=self.report(inventory_tables=tables)
        raw=next(t for t in r['controller_inventory'] if t['table']=='raw.events')
        self.assertEqual(raw['margin_rows'],-1)
        self.assertIn('controller_inventory_cap:raw.events',r['holds'])
        self.assertNotIn('controller_inventory_measurements_incomplete',r['holds'])
        self.assertIn('controller_inventory_measurements_incomplete',self.report()['holds'])

    def test_outbox_page_stream_does_not_inherit_metadata_row_cap(self):
        r=self.report(inventory_tables=[TableGrowth('ops.outbox',CONTROLLER_TABLE_CAP+1,0)])
        self.assertIsNone(r['controller_inventory'][0]['cap_rows'])
        self.assertIsNone(r['controller_inventory'][0]['margin_rows'])
        self.assertNotIn('controller_inventory_cap:ops.outbox',r['holds'])

    def test_unknown_duplicate_inventory_refused(self):
        for tables in ([TableGrowth('raw.other',0,0)], [TableGrowth('raw.events',0,0)]*2):
            with self.assertRaises(ValueError): self.report(inventory_tables=tables)

    def test_archive_domains_serial_time_and_measured_drop(self):
        r=self.complete(); a=r['archive']
        self.assertEqual(a['serial_estimated_microseconds'],1_500_000)
        self.assertEqual(a['serial_archive_and_drop_estimated_microseconds'],1_525_000)
        self.assertEqual(a['successor_window_margin_microseconds'],8_475_000)
        self.assertEqual(a['phases']['upload_wire']['measured_bytes_per_second'],
            {'numerator':200,'denominator':1})
        self.assertEqual(a['phases']['upload_wire']['required_bytes_per_second_to_finish_in_next_window'],
            {'numerator':2,'denominator':1})
        self.assertFalse(a['estimate_is_measured_end_to_end'])

    def test_accounted_verification_bytes_are_not_wire_bytes(self):
        r=self.complete(archive_workload=self.archive(verification_accounted_bytes=201,verification_requests=6))
        self.assertIn('verification_byte_limit_exceeded',r['holds'])
        self.assertIn('verification_request_limit_exceeded',r['holds'])
        self.assertNotIn('verification_byte_limit_exceeded',self.complete()['holds'])

    def test_verification_deadline_exact_boundary_refused(self):
        times=self.timings()
        times=[ByteTiming(t.phase,t.bytes_completed,1_000_000 if t.phase=='local_readback' else t.elapsed_microseconds,t.byte_domain) for t in times]
        self.assertIn('verification_time_estimate_exhausts_deadline',self.complete(phase_timings=times)['holds'])

    def test_incomplete_measurements_never_imply_zero_or_removal_eta(self):
        r=self.complete(phase_timings=self.timings()[:-1],partition_drop_microseconds=None)
        self.assertIsNone(r['archive']['serial_estimated_microseconds'])
        self.assertIsNone(r['archive']['serial_archive_and_drop_estimated_microseconds'])
        self.assertIn('byte_throughput_measurements_incomplete',r['holds'])
        self.assertIn('representative_partition_drop_measurement_missing',r['holds'])

    def test_ack_rates_and_duplicate_phases_refused(self):
        for times in ([ByteTiming('upload_wire',10,100,'ack_records')],self.timings()+self.timings()[:1]):
            with self.assertRaises(ValueError): self.complete(phase_timings=times)

    def test_exact_numbers_only(self):
        for name,value in [('elapsed_microseconds',0),('elapsed_microseconds',True),
            ('raw_relation_bytes_grown',-1),('database_bytes_grown',2.5),
            ('shared_relation_bytes_grown',{'ops.outbox':True})]:
            with self.subTest(name=name,value=value),self.assertRaises(ValueError):
                assess(self.sample(**{name:value}),window_seconds=10,filesystem_available_bytes=600,reserve_bytes=100)
        for key,value in [('window_seconds',True),('reserve_bytes',-1),('headroom_allowance_bytes',1.0),('partition_drop_microseconds',0)]:
            with self.subTest(key=key),self.assertRaises(ValueError): self.report(**{key:value})

    def test_even_complete_arithmetic_never_qualifies_72h_or_authorizes(self):
        r=self.complete(window_seconds=72*3600,filesystem_available_bytes=10**12)
        self.assertFalse(r['qualified_for_72h']); self.assertFalse(r['admission']); self.assertFalse(r['retirement_authorized'])
        self.assertIn('representative_end_to_end_archive_readback_removal_replay_unqualified',r['holds'])
        self.assertEqual(json.loads(json.dumps(r)),r)
        self.assertEqual(r,self.complete(window_seconds=72*3600,filesystem_available_bytes=10**12))

    def test_stored_interval_separates_raw_database_and_two_slot_space(self):
        r=assess(GrowthSample(2_998_663_011,169_680_896,
            {'ops.outbox':144_064_512,'core.protected_evidence':3_309_568},
            352_600_064,355_966_976),window_seconds=72*3600,
            filesystem_available_bytes=69_574_758_400,reserve_bytes=10*GIB)
        c=r['capacity']
        self.assertEqual(c['observed_database_growth_gib_per_hour'],'0.394237')
        self.assertLess(c['raw_relation_growth_bytes_per_window'],14*GIB)
        self.assertGreater(c['required_additional_peak_bytes_before_any_drop'],57*GIB)
        self.assertLess(c['headroom_margin_bytes'],0)
        self.assertIn('two_slot_headroom_insufficient',r['holds'])


if __name__=='__main__': unittest.main()
