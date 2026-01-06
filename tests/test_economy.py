import unittest
from src.mechanics.resources import Resource, ResourceManager, format_number

class TestEconomy(unittest.TestCase):
    def test_format_number(self):
        self.assertEqual(format_number(500), "500")
        self.assertEqual(format_number(1500), "1.50k")
        self.assertEqual(format_number(1000000), "1.00M")
        self.assertEqual(format_number(2500000000), "2.50B")

    def test_resource_logic(self):
        res = Resource("gold", "Gold", 0, 100)
        res.add(50)
        self.assertEqual(res.amount, 50)

        # Test Cap
        res.add(100)
        self.assertEqual(res.amount, 100)

        # Test Spending
        success = res.spend(50)
        self.assertTrue(success)
        self.assertEqual(res.amount, 50)

        fail = res.spend(100)
        self.assertFalse(fail)
        self.assertEqual(res.amount, 50)

    def test_production(self):
        res = Resource("mana", "Mana", 0)
        res.production_rate = 10.0 # 10 per second

        # Simulate 1 second (1000 ms)
        res.update(1000)
        self.assertAlmostEqual(res.amount, 10.0)

        # Simulate 0.5 second
        res.update(500)
        self.assertAlmostEqual(res.amount, 15.0)

if __name__ == '__main__':
    unittest.main()
