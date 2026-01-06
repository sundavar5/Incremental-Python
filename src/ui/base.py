import pygame
from src.engine.settings import *

class UIElement:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.active = True
        self.visible = True
        self.hovered = False

    def handle_event(self, event):
        if not self.active or not self.visible:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)

        return False

    def update(self, dt):
        pass

    def draw(self, surface):
        pass
