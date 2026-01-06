class PrestigeManager:
    def __init__(self):
        self.prestige_currency = 0
        self.total_prestige_currency = 0
        self.resets = 0

    def calculate_reward(self, lifetime_earnings):
        # Formula: cubic root of earnings / 1,000,000
        if lifetime_earnings < 1000000:
            return 0
        return int((lifetime_earnings / 1000000) ** (1/3))

    def prestige(self, lifetime_earnings):
        reward = self.calculate_reward(lifetime_earnings)
        if reward > 0:
            self.prestige_currency += reward
            self.total_prestige_currency += reward
            self.resets += 1
            return True
        return False
