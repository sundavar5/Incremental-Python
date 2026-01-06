import pygame
import random

class SpriteManager:
    def __init__(self):
        self.cache = {}

    def get_solid_color(self, width, height, color):
        key = f"solid_{width}_{height}_{color}"
        if key not in self.cache:
            surf = pygame.Surface((width, height))
            surf.fill(color)
            self.cache[key] = surf
        return self.cache[key]

    def generate_icon(self, seed_str, width=32, height=32):
        """
        Generates a procedural pixel art icon based on a seed string.
        Very simple implementation: symmetrical random pixels.
        """
        key = f"icon_{seed_str}_{width}_{height}"
        if key in self.cache:
            return self.cache[key]

        random.seed(seed_str)
        surf = pygame.Surface((width, height), pygame.SRCALPHA)

        # Base color
        base_color = (
            random.randint(50, 255),
            random.randint(50, 255),
            random.randint(50, 255)
        )

        # Draw symmetrical pattern
        for x in range(width // 2):
            for y in range(height):
                if random.random() > 0.5:
                    # Variation
                    c = list(base_color)
                    c[0] = max(0, min(255, c[0] + random.randint(-20, 20)))
                    c[1] = max(0, min(255, c[1] + random.randint(-20, 20)))
                    c[2] = max(0, min(255, c[2] + random.randint(-20, 20)))

                    surf.set_at((x, y), c)
                    surf.set_at((width - 1 - x, y), c) # Mirror

        # Border
        pygame.draw.rect(surf, (255, 255, 255), (0, 0, width, height), 1)

        self.cache[key] = surf
        return surf

sprite_manager = SpriteManager()
