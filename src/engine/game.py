import pygame
import sys
from src.engine.settings import *
from src.engine.events import event_manager, Event, EVENT_TICK, EVENT_SAVE, EVENT_BUILDING_BOUGHT, EVENT_UPGRADE_BOUGHT
from src.mechanics.resources import ResourceManager, format_number
from src.mechanics.buildings import Building
from src.mechanics.upgrades import Upgrade
from src.mechanics.prestige import PrestigeManager
from src.ui.manager import UIManager
from src.ui.widgets import Panel, Button, Label, ProgressBar
from src.data.definitions import RESOURCES_DATA, BUILDINGS_DATA, UPGRADES_DATA
from src.engine.save_system import SaveSystem
from src.assets.graphics import sprite_manager

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # Systems
        self.ui_manager = UIManager()
        self.resource_manager = ResourceManager()
        self.prestige_manager = PrestigeManager()

        self.buildings = {}
        self.upgrades = {}

        self.init_game_data()

        self.save_system = SaveSystem(
            self.resource_manager,
            self.buildings,
            self.upgrades,
            self.prestige_manager
        )

        # Try load
        self.save_system.load()

        # Recalculate rates after load
        self.recalculate_production()

        self.init_ui()

        self.last_save_time = pygame.time.get_ticks()

        # Subscribe to events
        event_manager.subscribe(EVENT_TICK, self.on_tick)
        event_manager.subscribe(EVENT_SAVE, self.on_save)
        event_manager.subscribe(EVENT_BUILDING_BOUGHT, self.on_building_bought)
        event_manager.subscribe(EVENT_UPGRADE_BOUGHT, self.on_upgrade_bought)

    def init_game_data(self):
        # Initialize Resources
        for res_data in RESOURCES_DATA:
            self.resource_manager.add_resource(
                res_data["id"],
                res_data["name"],
                res_data["initial"],
                res_data["cap"]
            )

        # Initialize Buildings
        for b_data in BUILDINGS_DATA:
            b = Building(
                b_data["id"],
                b_data["name"],
                b_data["desc"],
                b_data["cost"],
                b_data["scale"],
                b_data["prod"]
            )
            self.buildings[b_data["id"]] = b

        # Initialize Upgrades
        for u_data in UPGRADES_DATA:
            u = Upgrade(
                u_data["id"],
                u_data["name"],
                u_data["desc"],
                u_data["cost"],
                u_data["type"],
                u_data["value"],
                u_data.get("target")
            )
            self.upgrades[u_data["id"]] = u

    def init_ui(self):
        # --- Layout ---
        # Top Bar: Resources
        self.top_panel = Panel(0, 0, SCREEN_WIDTH, 60, (40, 40, 50))
        self.ui_manager.add_element(self.top_panel)

        # Resource Labels
        self.resource_labels = {}
        x_offset = 20
        for res_name, res in self.resource_manager.resources.items():
            lbl = Label(x_offset, 20, f"{res.display_name}: {format_number(res.amount)}")
            self.top_panel.add_child(lbl)
            self.resource_labels[res_name] = lbl
            x_offset += 150

        # Left Panel: Buildings
        self.left_panel = Panel(20, 80, 400, SCREEN_HEIGHT - 100, scrollable=True)
        self.ui_manager.add_element(self.left_panel)

        lbl_build = Label(20, 10, "Buildings", font_size=24, center=False)
        # Note: We don't add title to scrollable panel if we want it fixed header,
        # but for simplicity we add it. Or we make a container panel.
        # Let's keep it simple: It scrolls with content.
        self.left_panel.add_child(lbl_build)

        # Scrollable area (simplified as fixed list for now)
        y_offset = 50
        self.building_buttons = {}

        for b_id, b in self.buildings.items():
            # Create a sub-panel for each building entry
            # To avoid huge complexity in this single file, we verify layout simply
            icon = sprite_manager.generate_icon(b.name, 32, 32)
            btn = Button(20, y_offset, 360, 50, f"{b.name} (Lvl {b.count})",
                         callback=lambda bid=b_id: self.buy_building(bid), icon=icon)
            self.left_panel.add_child(btn)
            self.building_buttons[b_id] = btn

            # Cost label
            cost_str = ", ".join([f"{k}:{int(v)}" for k,v in b.get_cost().items()])
            lbl_cost = Label(25, y_offset + 30, f"Cost: {cost_str}", font_size=12, color=(150, 150, 150))
            self.left_panel.add_child(lbl_cost) # Note: this static label won't update easily without refactoring
            # Ideally, Button should render the cost itself or we need a dynamic label reference.
            # I will store the label ref.
            btn.cost_label = lbl_cost

            y_offset += 60

        # Center/Right: Upgrades & Info
        self.right_panel = Panel(440, 80, SCREEN_WIDTH - 460, SCREEN_HEIGHT - 100, scrollable=True)
        self.ui_manager.add_element(self.right_panel)

        lbl_upg = Label(20, 10, "Upgrades", font_size=24)
        self.right_panel.add_child(lbl_upg)

        y_offset = 50
        self.upgrade_buttons = {}
        for u_id, u in self.upgrades.items():
            icon = sprite_manager.generate_icon(u.name, 24, 24)
            btn = Button(20, y_offset, 300, 40, f"{u.name}",
                         callback=lambda uid=u_id: self.buy_upgrade(uid), icon=icon)
            self.right_panel.add_child(btn)
            self.upgrade_buttons[u_id] = btn
            y_offset += 50

        # Add a clicker button for manual resource gen
        self.clicker_btn = Button(SCREEN_WIDTH - 220, 100, 200, 200, "CLICK ME",
                                  callback=self.manual_click, font_size=32)
        self.ui_manager.add_element(self.clicker_btn)

        # Prestige Button (Hidden until some progress, but visible for now for testing)
        self.prestige_btn = Button(SCREEN_WIDTH - 220, 320, 200, 50, "Prestige Reset",
                                   callback=self.do_prestige, font_size=20)
        self.ui_manager.add_element(self.prestige_btn)

        # Prestige Info
        self.prestige_label = Label(SCREEN_WIDTH - 220, 380, "Prestige Currency: 0")
        self.ui_manager.add_element(self.prestige_label)

    def do_prestige(self):
        # Calculate current 'lifetime' earnings logic is tricky without tracking lifetime specifically.
        # For this prototype, we'll use current gold as a proxy for 'earnings this run'
        # In a real game, you'd track 'run_earnings'.
        current_gold = self.resource_manager.get_resource("gold").amount

        if self.prestige_manager.prestige(current_gold):
            # Reset Game State
            # 1. Reset Resources
            for res in self.resource_manager.resources.values():
                res.amount = res.initial

            # 2. Reset Buildings
            for b in self.buildings.values():
                b.count = 0

            # 3. Reset Upgrades
            for u in self.upgrades.values():
                u.purchased = False
                u.visible = False

            # 4. Restore UI state (buttons visible etc)
            for btn in self.upgrade_buttons.values():
                btn.visible = True

            # 5. Apply Prestige Bonus (e.g. 10% production bonus per prestige currency)
            # This is done in recalculate_production logic usually.
            # We need to add that logic there.

            print("Prestiged!")
            self.recalculate_production()
            self.update_ui()

    def manual_click(self):
        # Basic clicker mechanic
        self.resource_manager.get_resource("gold").add(1)
        self.update_ui()

    def buy_building(self, b_id):
        b = self.buildings[b_id]
        if b.buy(self.resource_manager):
            self.update_ui()

    def buy_upgrade(self, u_id):
        u = self.upgrades[u_id]
        if u.buy(self.resource_manager):
            self.update_ui()

    def recalculate_production(self):
        # Reset rates
        for res in self.resource_manager.resources.values():
            res.production_rate = 0.0

        # Apply Buildings
        for b in self.buildings.values():
            prod = b.get_production()
            for res_name, amount in prod.items():
                self.resource_manager.modify_production(res_name, amount)

        # Reset Building Multipliers and Apply Upgrades
        for b in self.buildings.values():
            b.multiplier = 1.0

            # Apply Prestige Bonus (10% per point)
            if self.prestige_manager.prestige_currency > 0:
                b.multiplier += (self.prestige_manager.prestige_currency * 0.10)

        for u in self.upgrades.values():
            if u.purchased:
                if u.effect_type == "multiplier_building":
                    if u.target_id in self.buildings:
                        self.buildings[u.target_id].multiplier *= u.effect_value
                elif u.effect_type == "multiplier_building_group":
                    for tid in u.trigger_req if isinstance(u.trigger_req, list) else u.target_id:
                        # definitions.py uses "target" field for this
                        if tid in self.buildings:
                            self.buildings[tid].multiplier *= u.effect_value

        # Now sum up
        for res in self.resource_manager.resources.values():
            res.production_rate = 0.0

        for b in self.buildings.values():
            prod = b.get_production()
            for res_name, amount in prod.items():
                self.resource_manager.modify_production(res_name, amount)

    def on_building_bought(self, event):
        self.recalculate_production()

    def on_upgrade_bought(self, event):
        self.recalculate_production()
        # Hide the button
        uid = event.data['upgrade_id']
        if uid in self.upgrade_buttons:
            self.upgrade_buttons[uid].visible = False

    def on_tick(self, event):
        dt = event.data['dt']
        self.resource_manager.update(dt)
        self.update_ui()

    def on_save(self, event):
        self.save_system.save()

    def update_ui(self):
        # Update Resource Labels
        for res_name, lbl in self.resource_labels.items():
            res = self.resource_manager.get_resource(res_name)
            rate = res.production_rate
            rate_str = f"+{format_number(rate)}/s" if rate > 0 else ""
            lbl.set_text(f"{res.display_name}: {format_number(res.amount)} {rate_str}")

        # Update Prestige Label
        self.prestige_label.set_text(f"Prestige Currency: {self.prestige_manager.prestige_currency}")

        # Update Building Buttons Text
        for b_id, btn in self.building_buttons.items():
            b = self.buildings[b_id]
            btn.text = f"{b.name} (Lvl {b.count})"

            # Update cost label
            cost_str = ", ".join([f"{k}: {format_number(v)}" for k,v in b.get_cost().items()])
            btn.cost_label.set_text(f"Cost: {cost_str}")

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        self.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.ui_manager:
                self.ui_manager.handle_event(event)

    def update(self):
        dt = self.clock.get_time()
        event_manager.post(Event(EVENT_TICK, {'dt': dt}))

        if self.ui_manager:
            self.ui_manager.update(dt)

        current_time = pygame.time.get_ticks()
        if current_time - self.last_save_time > SAVE_INTERVAL:
            event_manager.post(Event(EVENT_SAVE))
            self.last_save_time = current_time

    def draw(self):
        self.screen.fill(COLOR_BG)
        if self.ui_manager:
            self.ui_manager.draw(self.screen)
        pygame.display.flip()

    def quit(self):
        event_manager.post(Event(EVENT_SAVE))
        pygame.quit()
        sys.exit()
