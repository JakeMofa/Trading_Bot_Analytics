"""Bounded raw hash ranges retain multiplicities, fold and refusal semantics."""
import hashlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from controller import Budget, DeploymentHold
import metadata_inventory as inventory


class Ranges:
    def __init__(self, groups):
        self.groups = groups
        self.commands = []
        self.index = -1
        self.offset = 0

    def __call__(self, sql):
        self.commands.append(sql)
        if sql.startswith('DECLARE '):
            self.index += 1
            self.offset = 0
        if sql.startswith('FETCH '):
            rows = self.groups[self.index][self.offset:self.offset + 512]
            self.offset += len(rows)
            return rows
        return []


def folded(hashes):
    outer = hashlib.sha256()
    for start in range(0, len(hashes), 1024):
        outer.update(hashlib.sha256(''.join(hashes[start:start+1024]).encode()).hexdigest().encode())
    return {'count':len(hashes), 'digest':outer.hexdigest()}


class BinaryRanges(unittest.TestCase):
    def run_ranges(self, exchange, count, budget=None):
        return inventory._compact_ranges(exchange, 'raw.events',
            'generation_id,origin_id,source,event_id,content_hash', count, budget or Budget(30))

    def test_duplicate_keys_page_carry_empty_range_and_cross_range_witness(self):
        hashes = ['01'+'0'*62]*1023 + ['80'+'0'*62]*1026 + ['ff'+'0'*62]*3
        exchange = Ranges([[[h,True] for h in hashes[:1023]], [],
                           [[h,True] for h in hashes[1023:2049]], [[h,True] for h in hashes[2049:]]])
        self.assertEqual(self.run_ranges(exchange,len(hashes)), folded(hashes))
        declarations = [q for q in exchange.commands if q.startswith('DECLARE ')]
        self.assertEqual(len(declarations), 4)
        self.assertIn("lag(k,1,decode('"+hashes[0]+"','hex'))",declarations[2])
        self.assertIn("lag(k,1,decode('"+hashes[1023]+"','hex'))",declarations[3])
        self.assertTrue(all('COLLATE' not in q and len(q)<4096 for q in declarations))
        self.assertEqual(exchange.commands[-1], 'COMMIT;')

    def test_native_collation_failure_discards_partial_fold_without_commit(self):
        exchange = Ranges([[['01'+'0'*62,True]], [['40'+'0'*62,False]], [], []])
        self.assertIsNone(self.run_ranges(exchange,2))
        self.assertEqual(exchange.commands[-1],'CLOSE metadata_hashes;')
        self.assertNotIn('COMMIT;',exchange.commands)

    def test_bad_rows_count_and_server_refusal_never_commit(self):
        for groups,count in (([[['a'*64,1]],[],[],[]],1),
                             ([[['A'*64,True]],[],[],[]],1),
                             ([[['0'*64,True]],[],[],[]],2),
                             ([[['0'*64,True]],[],[],[]],0)):
            with self.subTest(groups=groups,count=count):
                exchange=Ranges(groups)
                with self.assertRaisesRegex(DeploymentHold,'metadata_snapshot_invalid'):
                    self.run_ranges(exchange,count)
                self.assertNotIn('COMMIT;',exchange.commands)
        exchange=Ranges([[],[],[],[]])
        def refusal(sql):
            if sql.startswith('FETCH '):raise DeploymentHold('outbox_psql_failed')
            return exchange(sql)
        with self.assertRaisesRegex(DeploymentHold,'outbox_psql_failed'):
            self.run_ranges(refusal,1)
        self.assertEqual(sum(q.startswith('DECLARE ') for q in exchange.commands),1)

    def test_deadline_before_next_range_never_commits(self):
        class Expired:
            def timeout(self):return 0
        exchange=Ranges([[],[],[],[]])
        with self.assertRaisesRegex(DeploymentHold,'deadline_exceeded'):
            self.run_ranges(exchange,0,Expired())
        self.assertEqual(exchange.commands,[])

    def test_large_raw_selects_ranges_but_limit_refuses_first(self):
        def exchange(sql):
            return [1_250_001] if sql.startswith('SELECT to_json(count(*)') else []
        with patch.object(inventory,'_compact_ranges',return_value={'count':1_250_001,'digest':'x'}) as ranges:
            self.assertEqual(inventory.metadata_digest(exchange,'raw.events','event_id',Budget(30),None)['count'],1_250_001)
            ranges.assert_called_once()
        with patch.object(inventory,'_compact_ranges') as ranges:
            with self.assertRaisesRegex(DeploymentHold,'metadata_inventory_limit'):
                inventory.metadata_digest(lambda sql:[inventory.MAX_ROWS+1] if sql.startswith('SELECT to_json(count(*)') else [],
                    'raw.events','event_id',Budget(30),None)
            ranges.assert_not_called()

