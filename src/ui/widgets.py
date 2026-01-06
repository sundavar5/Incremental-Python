import pygame
from src.ui.base import UIElement
from src.engine.settings import *

class Panel(UIElement):
    def __init__(self, x, y, width, height, color=COLOR_PANEL, scrollable=False):
        super().__init__(x, y, width, height)
        self.color = color
        self.children = []
        self.scrollable = scrollable
        self.scroll_y = 0
        self.content_height = 0

    def add_child(self, element):
        self.children.append(element)
        # Update content height (simplistic approach: max bottom Y of children relative to panel top)
        # This assumes element.rect.bottom is absolute.
        # Ideally we should switch to relative coordinates, but to keep changes minimal,
        # we will just calculate max extent.
        relative_bottom = element.rect.bottom - self.rect.top
        if relative_bottom > self.content_height:
            self.content_height = relative_bottom

    def handle_event(self, event):
        if not self.visible:
            return False

        # Handle scrolling
        if self.scrollable and event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_y -= event.y * 20
                # Clamp scroll
                max_scroll = max(0, self.content_height - self.rect.height)
                self.scroll_y = max(0, min(self.scroll_y, max_scroll))
                return True

        handled = False
        # Apply scroll offset for hit testing
        # We need to temporarily shift children rects or event pos
        # Shift event pos is easier

        original_pos = None
        if hasattr(event, 'pos') and self.scrollable:
             # Check if mouse is within panel first
             if not self.rect.collidepoint(event.pos):
                 return False # Don't process clicks outside panel (clipping logic)

             original_pos = event.pos
             # Map screen pos to scrolled content pos
             # content_y = screen_y + scroll_y
             event.pos = (original_pos[0], original_pos[1] + self.scroll_y)

        # Process children in reverse order (topmost first)
        for child in reversed(self.children):
            if child.handle_event(event):
                handled = True
                break

        if original_pos:
            event.pos = original_pos

        return handled

    def update(self, dt):
        if not self.visible:
            return
        for child in self.children:
            child.update(dt)

    def draw(self, surface):
        if not self.visible:
            return

        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, (50, 50, 55), self.rect, 1) # Border

        # Clipping for scrollable panels
        if self.scrollable:
            clip_rect = self.rect.inflate(-2, -2)
            original_clip = surface.get_clip()
            surface.set_clip(clip_rect)

            # Draw children with offset
            for child in self.children:
                # We need to draw the child at y - scroll_y
                # Since children have absolute rects, we temporarily move them
                original_y = child.rect.y
                child.rect.y -= int(self.scroll_y)

                # Check if visible in viewport to optimize
                if child.rect.bottom > self.rect.top and child.rect.top < self.rect.bottom:
                    child.draw(surface)

                child.rect.y = original_y # Restore

            surface.set_clip(original_clip)
        else:
            for child in self.children:
                child.draw(surface)


class Button(UIElement):
    def __init__(self, x, y, width, height, text, callback, font_size=FONT_SIZE_MAIN, icon=None):
        super().__init__(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font = pygame.font.SysFont("arial", font_size)
        self.bg_color = COLOR_BUTTON
        self.hover_color = COLOR_BUTTON_HOVER
        self.text_color = COLOR_TEXT
        self.icon = icon

    def handle_event(self, event):
        super().handle_event(event)
        if not self.active or not self.visible:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        return False

    def draw(self, surface):
        if not self.visible:
            return

        color = self.hover_color if self.hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1) # Border

        # Draw Icon
        text_offset_x = 0
        if self.icon:
            icon_rect = self.icon.get_rect(midleft=(self.rect.left + 5, self.rect.centery))
            surface.blit(self.icon, icon_rect)
            text_offset_x = icon_rect.width + 10

        # Draw Text
        text_surf = self.font.render(self.text, True, self.text_color)

        if self.icon:
            # Left align text if icon exists
            text_rect = text_surf.get_rect(midleft=(self.rect.left + 5 + text_offset_x, self.rect.centery))
        else:
            # Center text if no icon
            text_rect = text_surf.get_rect(center=self.rect.center)

        surface.blit(text_surf, text_rect)

class Label(UIElement):
    def __init__(self, x, y, text, font_size=FONT_SIZE_MAIN, color=COLOR_TEXT, center=False):
        # Width/Height are dynamic based on text, so we init with 0
        super().__init__(x, y, 0, 0)
        self.text = text
        self.font_size = font_size
        self.color = color
        self.font = pygame.font.SysFont("arial", font_size)
        self.center = center
        self.render_text()

    def set_text(self, text):
        if self.text != text:
            self.text = text
            self.render_text()

    def render_text(self):
        self.surface = self.font.render(self.text, True, self.color)
        self.rect.size = self.surface.get_size()

    def draw(self, surface):
        if not self.visible:
            return

        pos = self.rect.topleft
        if self.center:
            pos = (self.rect.x - self.rect.width // 2, self.rect.y)

        surface.blit(self.surface, pos)

class ProgressBar(UIElement):
    def __init__(self, x, y, width, height, max_value=100, color=COLOR_ACCENT):
        super().__init__(x, y, width, height)
        self.value = 0
        self.max_value = max_value
        self.color = color
        self.bg_color = (10, 10, 10)

    def set_value(self, value):
        self.value = max(0, min(value, self.max_value))

    def draw(self, surface):
        if not self.visible:
            return

        pygame.draw.rect(surface, self.bg_color, self.rect)

        if self.max_value > 0:
            fill_width = int((self.value / self.max_value) * self.rect.width)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
            pygame.draw.rect(surface, self.color, fill_rect)

        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1)
