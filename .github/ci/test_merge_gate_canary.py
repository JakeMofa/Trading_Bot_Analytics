import unittest
class GateCanary(unittest.TestCase):
    def test_deliberate_failure(self):
        self.fail("Disposable merge gate negative control")
