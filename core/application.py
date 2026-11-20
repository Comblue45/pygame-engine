from typing import Any

from copy import deepcopy

from dataclasses import dataclass

import pygame

from .entity import Entity
from .tag_system import TagSystem
from .layer_system import LayerSystem
from .event_system import EventSystem
from .asset_manager import AssetManager
from .content_manager import ContentManager
from .input import ActionKey, InputModes

class Application:

    def __init__(
            self,
            title: str = "Application",
            window_size: tuple[int, int] = (800, 600),
            fps: int = 60,
            starting_scene: list[Entity] | None = None
        ) -> None:
        self._title = title
        self._window_size = window_size
        self._fps = fps

        pygame.init()
        pygame.font.init()
        self._screen = pygame.display.set_mode(self._window_size)
        pygame.display.set_caption(self._title)
        self._clock = pygame.time.Clock()
        
        self._running = False
        self.delta_time = 0.0

        self._current_scene: list[Entity] = starting_scene if starting_scene is not None else []
        self._next_scene = None
        self._entities_to_remove: list[Entity] = []

        self.events: list[pygame.Event] = []

        self.pressed_keys: pygame.key.ScancodeWrapper = pygame.key.ScancodeWrapper()
        self.just_pressed_keys: pygame.key.ScancodeWrapper = pygame.key.ScancodeWrapper()
        self.just_released_keys: pygame.key.ScancodeWrapper = pygame.key.ScancodeWrapper()
        
        # Pylance cannot infer the fixed tuple length from tuple multiplication.
        self.pressed_mouse_buttons: tuple[bool, bool, bool] = (False,) * 3  # type: ignore[assignment]
        self.just_pressed_mouse_buttons: tuple[bool, bool, bool, bool, bool] = (False,) * 5  # type: ignore[assignment]
        self.just_released_mouse_buttons: tuple[bool, bool, bool, bool, bool] = (False,) * 5  # type: ignore[assignment]
        self.mouse_position: pygame.Vector2 = pygame.Vector2(0, 0)

        self._action_map: dict[str, list[ActionKey]] = {}
        self._triggered_actions: list[str] = []
        
        self._input_mode_map = {
            InputModes.MODE_PRESSED: lambda: self.pressed_keys,
            InputModes.MODE_JUST_PRESSED: lambda: self.just_pressed_keys,
            InputModes.MODE_JUST_RELEASED: lambda: self.just_released_keys,

            InputModes.MODE_MOUSE_PRESSED: lambda: self.pressed_mouse_buttons,
            InputModes.MODE_MOUSE_JUST_PRESSED: lambda: self.just_pressed_mouse_buttons,
            InputModes.MODE_MOUSE_JUST_RELEASED: lambda: self.just_released_mouse_buttons
        }

        self.LMB = 0
        self.MMB = 1
        self.RMB = 2

        self.tag_system = TagSystem()
        self.layer_system = LayerSystem()
        self.event_system = EventSystem()
        self.asset_manager = AssetManager()
        self.content_manager = ContentManager()

        self.camera_offset: pygame.Vector2 = pygame.Vector2()

    def set_scene(self, scene: list[Entity]) -> None:
        self._next_scene = scene

    def init_scene(self) -> None:
        for entity in self._current_scene:
            entity.setup(self)
        for entity in self._current_scene.copy():
            entity.internal_ready()
            entity.ready()

    def add_entity(self, entity: Entity) -> None:
        # Add seperate list for entities to add in _prepare_next_frame... (like _entities_to_remove)
        if entity in self._current_scene:
            raise ValueError("Entity was already added")

        self._current_scene.append(entity)

        if self._running:
            entity.setup(self)
            entity.internal_ready()
            entity.ready()

    def start(self) -> None:
        self._running = True

        print("APP: [IN]")

        self.init_scene()

        while self._running:
            self._prepare_next_frame()

            self._handle_time()
            self._handle_input()

            if not self._running:
                break
            
            self._handle_entities()

            self._screen.fill((0, 0, 0))
            self._handle_bliting()
            self._handle_rendering()

        pygame.quit()
        print("APP: [OUT]")

    def _handle_input(self) -> None:
        self.events = pygame.event.get()

        self.pressed_keys = pygame.key.get_pressed()
        self.just_pressed_keys = pygame.key.get_just_pressed()
        self.just_released_keys = pygame.key.get_just_released()

        self.pressed_mouse_buttons = pygame.mouse.get_pressed()
        self.just_pressed_mouse_buttons = pygame.mouse.get_just_pressed()
        self.just_released_mouse_buttons = pygame.mouse.get_just_released()
        self.mouse_position = pygame.Vector2(pygame.mouse.get_pos())

        for event in self.events:
            if event.type == pygame.QUIT:
                self.quit_application()

        for action in self._action_map:
            for key in self._action_map[action]:
                if self._check_action_key(key):
                    self._triggered_actions.append(action)
                    break

        # for action in self._action_map:
        #     if any(key in for key in self._action_map[action])

    def _handle_entities(self) -> None:
        for entity in self._current_scene.copy():
            entity.before_update()
            entity.update()
            entity.after_update()

    def _handle_bliting(self) -> None:
        if self._current_scene is None:
            return

        for entity in self.layer_system.rendering_iteratable():
            if entity.surface is not None and entity.visible:
                self._screen.blit(
                    entity.surface,
                    entity.screen_position,
                )

    def _handle_rendering(self) -> None:
        pygame.display.flip()

    def _handle_time(self) -> None:
        self.delta_time = self._clock.tick(self._fps) / 1000.0

    def _prepare_next_frame(self) -> None:
        if self._next_scene is not None:
            self._current_scene = self._next_scene
            self.init_scene()

        for entity in self._entities_to_remove:
            if entity in self._current_scene:
                entity.clear_hirachy()
                self._current_scene.remove(entity)
                self.tag_system.remove_entity(entity)
                self.layer_system.remove_entity(entity)
                entity.remove_all_callbacks()

        self._entities_to_remove.clear()

        self._triggered_actions.clear()

    def remove_entity(self, entity: Entity) -> None:
        if not entity in self._current_scene:
            raise ValueError("Entity not found in scene")

        if entity not in self._entities_to_remove:
            self._entities_to_remove.append(entity) # seperate list until the tag system

    def get_fps(self) -> float:
        return self._clock.get_fps()

    def quit_application(self) -> None:
        self._running = False

    def add_event(self, event: str, entities: list[Entity] | None = None) -> None:
        self.event_system.add_event(event, entities)

    def trigger_event(self, event: str, event_data: Any) -> None:
        self.event_system.trigger_event(event, event_data)

    def remove_event(self, event: str) -> None:
        self.event_system.remove_event(event)

    @property
    def action_map(self) -> dict[str, list[ActionKey]]:
        # Deepcopy (and not only copy) to prevent list[int] from being modfialable
        return deepcopy(self._action_map)
    @action_map.setter
    def action_map(self, action_map: dict[str, list[ActionKey]]) -> None:
        # Deepcopy (and not only copy) to prevent list[int] from being modfialable
        self._action_map = deepcopy(action_map)

    @property
    def triggered_actions(self) -> list[str]:
        return self._triggered_actions.copy()

    def add_to_action_map(self, action: str, keys: list[ActionKey]) -> None:
        if action in self._action_map:
            raise ValueError("Action was already added")

        self._action_map[action] = keys

    def edit_action_map(self, action: str, keys: list[ActionKey]) -> None:
        if not action in self._action_map:
            raise ValueError("Action not found")

        self._action_map[action] = keys

    def remove_from_action_map(self, action: str) -> None:
        if not action in self._action_map:
            raise ValueError("Action was not found")

        del self._action_map[action]

    def action_triggered(self, action: str) -> bool:
        return action in self._triggered_actions

    def _check_action_key(self, action_key: ActionKey) -> bool:
        if not action_key in self._input_mode_map:
            pass

        triggered_keys = self._input_mode_map[action_key.mode]()
        
        return triggered_keys[action_key.key]

if __name__ == "__main__":
    test_surface = pygame.Surface((100, 100))
    test_surface.fill((255, 0, 0))

    def ready():
        print("Entity ready!")
    def update():
        print(entity.app.get_fps())

    entity = Entity(
                position=pygame.Vector2(100, 100),
                surface=test_surface,
            )
    entity.ready = ready
    entity.update = update

    app = Application(
        title="Rendering Test",
        starting_scene=[
            entity
        ]
    )
    app.start()