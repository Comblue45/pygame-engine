from typing import Any

from core.entity import Entity

class EventSystem:

    def __init__(self) -> None:
        self._events: dict[str, list[Entity]] = {}

    def add_event(self, event: str, entities: list[Entity] | None = None) -> None:
        if event in self._events:
            raise ValueError("Event already added")

        self._events[event] = entities if entities is not None else []

    def remove_event(self, event: str) -> None:
        if not event in self._events:
            raise ValueError("Event not found")

        del self._events[event]

    def add_entity(self, entity: Entity) -> None:
        for event in entity._event_map:
            if not event in self._events:
                raise ValueError("Event not found")
            if entity in self._events[event]:
                raise ValueError("Entity already in event")

            self._events[event].append(entity)


    def update_entity(self, entity: Entity, events: list[str]) -> None:
        for event in events:
            if event not in self._events:
                raise ValueError("Event not found")

        for registered_entities in self._events.values():
            if entity in registered_entities:
                registered_entities.remove(entity)

        for event in events:
            if entity in self._events[event]:
                raise ValueError("Entity already in event")

            self._events[event].append(entity)


    def remove_entity(self, event: str, entity: Entity) -> None:
        if event not in self._events:
            raise ValueError("Event not found")

        if entity not in self._events[event]:
            raise ValueError("Entity not in event")

        self._events[event].remove(entity)

    def trigger_event(self, event: str, event_data: Any) -> None:
        if not event in self._events:
            raise ValueError("Event not found")

        for entity in self._events[event].copy():
            if event_data is not None:
                entity._event_map[event](event_data)
            else:
                entity._event_map[event]()