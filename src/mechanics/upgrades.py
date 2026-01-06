from src.engine.events import event_manager, Event, EVENT_UPGRADE_BOUGHT

class Upgrade:
    def __init__(self, id, name, description, cost, effect_type, effect_value, target_id=None, trigger_req=None):
        """
        id: Unique ID
        name: Display name
        cost: {resource_name: amount}
        effect_type: "multiplier_building", "multiplier_global", "unlock"
        effect_value: float (e.g., 2.0 for x2)
        target_id: ID of building or resource affected
        trigger_req: condition to appear (e.g. {'building_id': 10})
        """
        self.id = id
        self.name = name
        self.description = description
        self.cost = cost
        self.effect_type = effect_type
        self.effect_value = effect_value
        self.target_id = target_id
        self.trigger_req = trigger_req

        self.purchased = False
        self.visible = False # Discovered or not

    def check_visibility(self, buildings, resources):
        if self.visible or self.purchased:
            return True

        if not self.trigger_req:
            self.visible = True
            return True

        # Check requirements logic here (simplified)
        self.visible = True
        return True

    def buy(self, resource_manager):
        if self.purchased:
            return False

        # Check affordability
        can_afford = True
        for res_name, amount in self.cost.items():
            res = resource_manager.get_resource(res_name)
            if not res or not res.can_afford(amount):
                can_afford = False
                break

        if can_afford:
            for res_name, amount in self.cost.items():
                resource_manager.get_resource(res_name).spend(amount)

            self.purchased = True
            event_manager.post(Event(EVENT_UPGRADE_BOUGHT, {'upgrade_id': self.id}))
            return True
        return False
