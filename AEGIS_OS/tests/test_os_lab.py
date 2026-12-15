import unittest
from aegis.os_lab import cpu_schedule, page_replacement, banker, disk_schedule, file_allocation

class OSLabTests(unittest.TestCase):
    def test_fcfs_waiting_turnaround(self):
        r=cpu_schedule({'algorithm':'fcfs','processes':[{'name':'P1','arrival':0,'burst':5},{'name':'P2','arrival':1,'burst':3}]})
        self.assertEqual(r['averages']['waiting'],2.0)
        self.assertEqual(r['processes'][1]['turnaround'],7)
    def test_round_robin_completes_all(self):
        r=cpu_schedule({'algorithm':'rr','quantum':2,'processes':[{'name':'A','arrival':0,'burst':5},{'name':'B','arrival':1,'burst':2}]})
        self.assertEqual(len(r['processes']),2)
        self.assertEqual(max(x['completion'] for x in r['processes']),7)
    def test_lru_faults(self):
        r=page_replacement({'algorithm':'lru','frames':3,'references':[1,2,3,1,4]})
        self.assertEqual(r['page_faults'],4)
        self.assertEqual(r['hits'],1)
    def test_banker_safe_sequence(self):
        r=banker({'allocation':[[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],'maximum':[[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]],'available':[3,3,2]})
        self.assertTrue(r['safe'])
        self.assertEqual(len(r['safe_sequence']),5)
    def test_sstf_movement(self):
        r=disk_schedule({'algorithm':'sstf','requests':[98,183,37,122,14,124,65,67],'head':53,'disk_size':200})
        self.assertEqual(r['total_movement'],236)
    def test_contiguous_allocation(self):
        r=file_allocation({'algorithm':'contiguous','blocks':20,'files':[{'name':'a','size':3},{'name':'b','size':4}]})
        self.assertEqual(r['used_blocks'],7)
    def test_invalid_page_count(self):
        with self.assertRaises(ValueError): page_replacement({'algorithm':'lru','frames':0,'references':[1]})

if __name__=='__main__': unittest.main()
