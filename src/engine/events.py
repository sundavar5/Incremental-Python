class EventManager:
    def __init__(self):
        self.listeners = {}

    def subscribe(self, event_type, listener):
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        self.listeners[event_type].append(listener)

    def unsubscribe(self, event_type, listener):
        if event_type in self.listeners:
            if listener in self.listeners[event_type]:
                self.listeners[event_type].remove(listener)

    def post(self, event):
        """
        Post an event to all subscribers.
        Event should be an object with a 'type' attribute, or a string.
        """
        event_type = getattr(event, 'type', event)
        if event_type in self.listeners:
            for listener in self.listeners[event_type]:
                listener(event)

# Global event manager instance
event_manager = EventManager()

# Event Types
class Event:
    def __init__(self, type_name, data=None):
        self.type = type_name
        self.data = data if data else {}

# Common Event Strings
EVENT_RESOURCE_UPDATE = "resource_update"
EVENT_BUILDING_BOUGHT = "building_bought"
EVENT_UPGRADE_BOUGHT = "upgrade_bought"
EVENT_TICK = "tick"
EVENT_SAVE = "save_game"
