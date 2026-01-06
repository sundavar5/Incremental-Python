import json
import os
from src.engine.events import event_manager, Event

SAVE_FILE = "savegame.json"

class SaveSystem:
    def __init__(self, resource_manager, buildings, upgrades, prestige_manager):
        self.rm = resource_manager
        self.buildings = buildings
        self.upgrades = upgrades
        self.pm = prestige_manager

    def save(self):
        data = {
            "resources": {k: v.amount for k, v in self.rm.resources.items()},
            "buildings": {b.id: b.count for b in self.buildings.values()},
            "upgrades": [u.id for u in self.upgrades.values() if u.purchased],
            "prestige": {
                "currency": self.pm.prestige_currency,
                "total": self.pm.total_prestige_currency,
                "resets": self.pm.resets
            }
        }
        try:
            with open(SAVE_FILE, 'w') as f:
                json.dump(data, f)
            print("Game Saved.")
        except Exception as e:
            print(f"Failed to save: {e}")

    def load(self):
        if not os.path.exists(SAVE_FILE):
            return False

        try:
            with open(SAVE_FILE, 'r') as f:
                data = json.load(f)

            # Load Resources
            if "resources" in data:
                for k, v in data["resources"].items():
                    if k in self.rm.resources:
                        self.rm.resources[k].amount = v

            # Load Buildings
            if "buildings" in data:
                for bid, count in data["buildings"].items():
                    if bid in self.buildings:
                        self.buildings[bid].count = count

            # Load Upgrades
            if "upgrades" in data:
                for uid in data["upgrades"]:
                    if uid in self.upgrades:
                        self.upgrades[uid].purchased = True

            # Load Prestige
            if "prestige" in data:
                self.pm.prestige_currency = data["prestige"].get("currency", 0)
                self.pm.total_prestige_currency = data["prestige"].get("total", 0)
                self.pm.resets = data["prestige"].get("resets", 0)

            print("Game Loaded.")
            return True
        except Exception as e:
            print(f"Failed to load: {e}")
            return False
