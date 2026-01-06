import math

def format_number(num):
    """
    Formats large numbers into readable strings (e.g., 1.2k, 1.5M, 3.4B).
    Supports up to very large numbers using standard suffixes.
    """
    if num < 1000:
        return f"{int(num)}"

    suffixes = [
        "", "k", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No",
        "Dc", "Ud", "Dd", "Td", "Qad", "Qid", "Sxd", "Spd", "Od", "Nd", "Vg"
    ]

    magnitude = 0
    while abs(num) >= 1000 and magnitude < len(suffixes) - 1:
        magnitude += 1
        num /= 1000.0

    return f"{num:.2f}{suffixes[magnitude]}"

class Resource:
    def __init__(self, name, display_name, initial_amount=0, cap=None):
        self.name = name
        self.display_name = display_name
        self.amount = float(initial_amount)
        self.cap = float(cap) if cap is not None else float('inf')
        self.production_rate = 0.0 # Amount per second

    def add(self, amount):
        self.amount += amount
        if self.amount > self.cap:
            self.amount = self.cap
        # Don't go below zero usually, unless debt mechanic exists
        if self.amount < 0:
            self.amount = 0

    def can_afford(self, cost):
        return self.amount >= cost

    def spend(self, cost):
        if self.can_afford(cost):
            self.amount -= cost
            return True
        return False

    def update(self, dt):
        # dt is in milliseconds
        production_per_tick = self.production_rate * (dt / 1000.0)
        self.add(production_per_tick)

class ResourceManager:
    def __init__(self):
        self.resources = {}

    def add_resource(self, name, display_name, initial=0, cap=None):
        self.resources[name] = Resource(name, display_name, initial, cap)

    def get_resource(self, name):
        return self.resources.get(name)

    def update(self, dt):
        for res in self.resources.values():
            res.update(dt)

    def modify_production(self, name, amount):
        if name in self.resources:
            self.resources[name].production_rate += amount

    def get_production_rate(self, name):
        if name in self.resources:
            return self.resources[name].production_rate
        return 0.0
