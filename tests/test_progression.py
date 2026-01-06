import unittest
from src.mechanics.resources import ResourceManager
from src.mechanics.buildings import Building
from src.mechanics.upgrades import Upgrade

class TestProgression(unittest.TestCase):
    def setUp(self):
        self.rm = ResourceManager()
        self.rm.add_resource("gold", "Gold", 100)

    def test_buy_building(self):
        # Cost 10 gold, scales by 1.1, produces 1 gold/sec
        mine = Building("mine", "Mine", "Desc", {"gold": 10}, 1.1, {"gold": 1})

        # Buy 1st
        success = mine.buy(self.rm)
        self.assertTrue(success)
        self.assertEqual(mine.count, 1)
        self.assertEqual(self.rm.get_resource("gold").amount, 90)

        # Check Next Cost (10 * 1.1^1 = 11)
        next_cost = mine.get_cost()["gold"]
        self.assertEqual(next_cost, 11)

        # Buy 2nd
        success = mine.buy(self.rm)
        self.assertTrue(success)
        self.assertEqual(mine.count, 2)
        self.assertEqual(self.rm.get_resource("gold").amount, 79) # 90 - 11

    def test_buy_upgrade(self):
        upg = Upgrade("pickaxe", "Better Pickaxe", "Desc", {"gold": 50}, "multiplier_building", 2.0, "mine")

        success = upg.buy(self.rm)
        self.assertTrue(success)
        self.assertTrue(upg.purchased)
        self.assertEqual(self.rm.get_resource("gold").amount, 50)

        # Try buying again
        success = upg.buy(self.rm)
        self.assertFalse(success)
        self.assertEqual(self.rm.get_resource("gold").amount, 50)

if __name__ == '__main__':
    unittest.main()
