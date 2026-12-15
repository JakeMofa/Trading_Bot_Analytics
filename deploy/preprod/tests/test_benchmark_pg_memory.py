"""Pure quota selection and drift refusal; no Docker, SQL, or resource changes."""
from dataclasses import FrozenInstanceError
import json
import os
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import benchmark_pg_memory as m
from controller import HostBinding, INSTANCE, BENCHMARK_INSTANCE, DeploymentHold


class MemoryProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'profile.json'
        self.binding = HostBinding(BENCHMARK_INSTANCE, 'preprod', 'Tradebot', False, False, False)
        self.patches = [patch.object(m, 'PROFILE_PATH', self.path),
                        patch.object(m, '_ROOT_UID', os.getuid()),
                        patch.object(m.HostBinding, 'from_marker', return_value=self.binding)]
        self.mock_binding = None
        for item in self.patches:
            self.mock_binding = item.start()
            self.addCleanup(item.stop)
        self.doc = dict(version=1, profile_id=m.BENCHMARK_PROFILE,
                        instance=BENCHMARK_INSTANCE, postgres_id='a'*64,
                        postgres_volume=m.POSTGRES_VOLUME,
                        memory_bytes=m.BENCHMARK_BYTES, memory_swap_bytes=m.BENCHMARK_BYTES)

    def write(self, doc=None):
        self.path.write_text(json.dumps(self.doc if doc is None else doc))
        self.path.chmod(0o600)

    def test_default_absence_requires_no_host_read_and_rejects_any_later_appearance(self):
        profile = m.resolve_profile()
        self.mock_binding.assert_not_called()
        self.assertEqual((profile.profile_id, profile.memory_bytes, profile.postgres_id, profile.receipt_sha256),
                         (m.DEFAULT_PROFILE, m.DEFAULT_BYTES, None, None))
        profile.assert_unchanged()
        self.write()
        with self.assertRaises(DeploymentHold): profile.assert_unchanged()

    def test_exact_benchmark_profile_is_frozen_and_rechecks_receipt(self):
        self.write(); p = m.resolve_profile()
        self.assertEqual((p.memory_bytes, p.postgres_id, p.postgres_volume),
                         (m.BENCHMARK_BYTES, 'a'*64, m.POSTGRES_VOLUME))
        self.assertEqual(len(p.receipt_sha256), 64)
        p.assert_unchanged()
        with self.assertRaises(FrozenInstanceError): p.memory_bytes = m.DEFAULT_BYTES
        self.path.unlink()
        with self.assertRaises(DeploymentHold): p.assert_unchanged()

    def test_exact_large_profile_and_cross_sized_receipts_refuse(self):
        self.write(self.doc | dict(profile_id=m.LARGE_PROFILE,memory_bytes=m.LARGE_BYTES,memory_swap_bytes=m.LARGE_BYTES))
        profile=m.resolve_profile()
        self.assertEqual((profile.profile_id,profile.memory_bytes),(m.LARGE_PROFILE,2684354560))
        profile.assert_unchanged()
        for update in ({'memory_bytes':m.BENCHMARK_BYTES}, {'memory_swap_bytes':m.BENCHMARK_BYTES},
                       {'profile_id':m.BENCHMARK_PROFILE}, {'memory_bytes':True}):
            with self.subTest(update=update):
                self.write(self.doc | dict(profile_id=m.LARGE_PROFILE,memory_bytes=m.LARGE_BYTES,memory_swap_bytes=m.LARGE_BYTES) | update)
                with self.assertRaises(DeploymentHold):m.resolve_profile()

    def test_unknown_fields_values_and_bool_numeric_are_refused(self):
        changes = [{'version':True}, {'version':2}, {'memory_bytes':True},
                   {'memory_swap_bytes':True}, {'memory_bytes':m.DEFAULT_BYTES},
                   {'memory_swap_bytes':2*m.BENCHMARK_BYTES}, {'profile_id':m.DEFAULT_PROFILE},
                   {'postgres_id':'A'*64}, {'postgres_id':'a'*63}, {'postgres_volume':'other'},
                   {'instance':INSTANCE}, {'unexpected':False}]
        for update in changes:
            with self.subTest(update=update):
                self.write(self.doc | update)
                with self.assertRaises(DeploymentHold): m.resolve_profile()
        self.write({k:v for k,v in self.doc.items() if k!='version'})
        with self.assertRaises(DeploymentHold): m.resolve_profile()

    def test_foreign_and_unsafe_host_binding_cannot_enable_profile(self):
        self.write()
        for binding in (HostBinding(INSTANCE,'preprod','Tradebot',False,False,False),
                        HostBinding(BENCHMARK_INSTANCE,'production','Tradebot',False,False,False),
                        HostBinding(BENCHMARK_INSTANCE,'preprod','Tradebot',True,False,False)):
            with self.subTest(binding=binding), patch.object(m.HostBinding,'from_marker',return_value=binding):
                with self.assertRaises(DeploymentHold): m.resolve_profile()

    def test_symlink_hardlink_bad_modes_owner_and_oversize_are_refused(self):
        self.write(); other=self.path.with_name('other')
        os.link(self.path, other)
        with self.assertRaises(DeploymentHold): m.resolve_profile()
        other.unlink()
        for mode in (0o400,0o640,0o660,0o644):
            self.path.chmod(mode)
            with self.assertRaises(DeploymentHold): m.resolve_profile()
        self.path.chmod(0o600)
        with patch.object(m,'_ROOT_UID',os.getuid()+1):
            with self.assertRaises(DeploymentHold): m.resolve_profile()
        self.path.unlink(); self.path.symlink_to(other)
        with self.assertRaises(DeploymentHold): m.resolve_profile()
        self.path.unlink(); self.path.write_bytes(b'x'*4097); self.path.chmod(0o600)
        with self.assertRaises(DeploymentHold): m.resolve_profile()

    def test_byte_identical_replacement_is_drift_not_implicit_rollback(self):
        self.write(); p=m.resolve_profile(); raw=self.path.read_bytes()
        replacement=self.path.with_name('new'); replacement.write_bytes(raw); replacement.chmod(0o600)
        replacement.replace(self.path)
        with self.assertRaises(DeploymentHold): p.assert_unchanged()
        fresh=m.resolve_profile(); self.path.unlink()
        with self.assertRaises(DeploymentHold): fresh.assert_unchanged()
        # A separately resolved default is only a read contract, no quota update.
        self.assertEqual(m.resolve_profile().memory_bytes,m.DEFAULT_BYTES)

    def test_invalid_json_duplicate_keys_directory_and_fifo_are_refused(self):
        for raw in (b'null',b'[]',b'{',b'{"version":1,"version":1}',b''):
            self.path.write_bytes(raw);self.path.chmod(0o600)
            with self.assertRaises(DeploymentHold):m.resolve_profile()
        self.path.unlink(); self.path.mkdir()
        with self.assertRaises(DeploymentHold):m.resolve_profile()
        self.path.rmdir();os.mkfifo(self.path,0o600)
        with self.assertRaises(DeploymentHold):m.resolve_profile()

    def test_default_rejects_dangling_symlink_and_present_profile_mutation(self):
        p=m.resolve_profile();self.path.symlink_to(self.path.with_name('missing'))
        with self.assertRaises(DeploymentHold):p.assert_unchanged()
        self.path.unlink();self.write();p=m.resolve_profile()
        self.write(self.doc|{'postgres_id':'b'*64})
        with self.assertRaises(DeploymentHold):p.assert_unchanged()


class PublicEvidenceTests(unittest.TestCase):
    def value(self, named=False):
        return dict(profile_id=m.BENCHMARK_PROFILE if named else m.DEFAULT_PROFILE,
                    memory_bytes=m.BENCHMARK_BYTES if named else m.DEFAULT_BYTES,
                    memory_swap_bytes=m.BENCHMARK_BYTES if named else m.DEFAULT_BYTES,
                    postgres_id='a'*64,postgres_volume=m.POSTGRES_VOLUME,
                    receipt_sha256='b'*64 if named else None)

    def test_exact_profiles_and_detached_normalized_public_copy(self):
        for named,host in ((False,INSTANCE),(False,BENCHMARK_INSTANCE),(True,BENCHMARK_INSTANCE)):
            value=self.value(named);result=m.validate_public_evidence(value,host)
            self.assertEqual(result,value);self.assertIsNot(result,value)
            self.assertFalse(any('path' in key for key in result))

    def test_large_evidence_keeps_exact_host_profile_and_byte_pair(self):
        value=self.value(True)|dict(profile_id=m.LARGE_PROFILE,memory_bytes=m.LARGE_BYTES,memory_swap_bytes=m.LARGE_BYTES)
        self.assertEqual(m.validate_public_evidence(value,BENCHMARK_INSTANCE),value)
        for update in ({'memory_bytes':m.BENCHMARK_BYTES},{'profile_id':m.BENCHMARK_PROFILE},
                       {'memory_swap_bytes':m.BENCHMARK_BYTES},{'profile_id':[]}):
            with self.subTest(update=update),self.assertRaises(DeploymentHold):
                m.validate_public_evidence(value|update,BENCHMARK_INSTANCE)
        with self.assertRaises(DeploymentHold):m.validate_public_evidence(value,INSTANCE)

    def test_wrong_host_size_swap_identity_and_unknown_fields_refuse(self):
        for named in (False,True):
            original=self.value(named)
            updates=[{'profile_id':'unknown'},{'memory_bytes':True},{'memory_swap_bytes':False},
                     {'memory_bytes':0},{'memory_swap_bytes':2*m.BENCHMARK_BYTES},
                     {'postgres_id':'A'*64},{'postgres_id':None},{'postgres_volume':'other'},
                     {'unexpected':True},{'receipt_sha256':'bad'}]
            updates.append({'memory_bytes':m.DEFAULT_BYTES if named else m.BENCHMARK_BYTES})
            updates.append({'receipt_sha256':None if named else 'b'*64})
            for update in updates:
                with self.subTest(named=named,update=update):
                    with self.assertRaises(DeploymentHold):
                        m.validate_public_evidence(original|update,BENCHMARK_INSTANCE)
            with self.assertRaises(DeploymentHold):
                m.validate_public_evidence({k:v for k,v in original.items() if k!='postgres_id'},BENCHMARK_INSTANCE)
        for host in (INSTANCE,'production',None):
            with self.assertRaises(DeploymentHold):m.validate_public_evidence(self.value(True),host)
        for malformed in (None,[],True):
            with self.assertRaises(DeploymentHold):m.validate_public_evidence(malformed,BENCHMARK_INSTANCE)


if __name__=='__main__':unittest.main()
