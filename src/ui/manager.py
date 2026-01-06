from src.ui.base import UIElement

class UIManager:
    def __init__(self):
        self.elements = []

    def add_element(self, element):
        self.elements.append(element)

    def remove_element(self, element):
        if element in self.elements:
            self.elements.remove(element)

    def clear(self):
        self.elements = []

    def handle_event(self, event):
        # Process in reverse order to handle clicks on top elements first
        for element in reversed(self.elements):
            if element.handle_event(event):
                break

    def update(self, dt):
        for element in self.elements:
            element.update(dt)

    def draw(self, surface):
        for element in self.elements:
            element.draw(surface)
