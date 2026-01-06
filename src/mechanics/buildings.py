from src.engine.events import event_manager, Event, EVENT_BUILDING_BOUGHT

class Building:
    def __init__(self, id, name, description, base_cost, cost_scaling, production):
        """
        id: Unique identifier
        name: Display name
        description: Flavor text
        base_cost: Dictionary {resource_name: amount}
        cost_scaling: Multiplier for cost increase per level (e.g. 1.15)
        production: Dictionary {resource_name: amount_per_sec}
        """
        self.id = id
        self.name = name
        self.description = description
        self.base_cost = base_cost
        self.cost_scaling = cost_scaling
        self.base_production = production

        self.count = 0
        self.multiplier = 1.0

    def get_cost(self, n=1):
        """
        Calculate cost for the next 'n' buildings.
        Current simple formula: base * (scaling ^ count)
        """
        # Simplified cost for 1 building
        # Todo: Implement summation for buying multiple
        costs = {}
        for res, amount in self.base_cost.items():
            costs[res] = amount * (self.cost_scaling ** self.count)
        return costs

    def get_production(self):
        prod = {}
        for res, amount in self.base_production.items():
            prod[res] = amount * self.count * self.multiplier
        return prod

    def buy(self, resource_manager):
        costs = self.get_cost(1)

        # Check affordability
        can_afford = True
        for res_name, amount in costs.items():
            res = resource_manager.get_resource(res_name)
            if not res or not res.can_afford(amount):
                can_afford = False
                break

        if can_afford:
            # Spend resources
            for res_name, amount in costs.items():
                resource_manager.get_resource(res_name).spend(amount)

            self.count += 1

            # Apply production boost
            # We need to inform resource manager about new rates.
            # However, since RM rates are usually sums, it's easier to recalculate totals
            # or add the delta.
            # For this architecture, let's assume the Game logic recalculates rates
            # or we pass the delta here.

            # Let's fire an event so the game logic can update rates
            event_manager.post(Event(EVENT_BUILDING_BOUGHT, {'building_id': self.id}))
            return True

        return False
