import unittest
import os
import json
from src.mechanics.resources import ResourceManager
from src.mechanics.buildings import Building
from src.mechanics.upgrades import Upgrade
from src.mechanics.prestige import PrestigeManager
from src.engine.save_system import SaveSystem, SAVE_FILE

class TestSaveLoad(unittest.TestCase):
    def setUp(self):
        self.rm = ResourceManager()
        self.rm.add_resource("gold", "Gold", 0)
        self.buildings = {"mine": Building("mine", "Mine", "", {"gold": 10}, 1.1, {"gold": 1})}
        self.upgrades = {}
        self.pm = PrestigeManager()

        self.save_sys = SaveSystem(self.rm, self.buildings, self.upgrades, self.pm)

        # Cleanup
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)

    def tearDown(self):
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)

    def test_save_and_load(self):
        # Modify state
        self.rm.get_resource("gold").amount = 500
        self.buildings["mine"].count = 5
        self.pm.prestige_currency = 10

        # Save
        self.save_sys.save()
        self.assertTrue(os.path.exists(SAVE_FILE))

        # Reset state to zero
        self.rm.get_resource("gold").amount = 0
        self.buildings["mine"].count = 0
        self.pm.prestige_currency = 0

        # Load
        success = self.save_sys.load()
        self.assertTrue(success)

        # Verify
        self.assertEqual(self.rm.get_resource("gold").amount, 500)
        self.assertEqual(self.buildings["mine"].count, 5)
        self.assertEqual(self.pm.prestige_currency, 10)

if __name__ == '__main__':
    unittest.main()
