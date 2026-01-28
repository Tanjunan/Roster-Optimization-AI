import unittest
from main import RosterOptimizer
from datetime import datetime

class TestRosterLogic(unittest.TestCase):
    def setUp(self):
        # Sample data for testing
        self.staff = {'TestWorker': {'rate': 25.00}}
        self.start_date = datetime(2026, 2, 2)
        self.optimizer = RosterOptimizer(self.staff, self.start_date)

    def test_initialization(self):
        """Test if the optimizer initializes with the correct workers."""
        self.assertEqual(self.optimizer.workers, ['TestWorker'])

    def test_objective_setup(self):
        """Test if the objective function can be set without errors."""
        try:
            self.optimizer.set_objective()
            exists = True
        except Exception:
            exists = False
        self.assertTrue(exists)

if __name__ == '__main__':
    unittest.main()