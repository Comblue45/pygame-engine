import pygame

from .widget import GUIWidget
from .text import Text

class Button(GUIWidget):

    def __init__(
        self,
        text: Text,
        texture: str | None = None,
        color: str | tuple[int, int, int] = "red",
        size: tuple[int, int] = (300, 100),
        visible_for_pressing: bool = True,
        *args, 
        **kwargs
        ) -> None:
        super().__init__(*args, **kwargs)
        self.text = text
        self._texture = texture
        self._color = color
        self._size = size

        self.box = self.get_box_by_surface()

        self.text.set_parent(self)

        self._visible_for_pressing = visible_for_pressing

        self._on_ready.append(self._setup_button)

        self.EVENT_PRESSED = self.EVENT_NAME + ":pressed"
        self.EVENT_JUST_PRESSED = self.EVENT_NAME + ":just-pressed"

    @property
    def color(self) -> str | tuple[int, int, int]:
        return self._color
    @color.setter
    def color(self, color: str | tuple[int, int, int]) -> None:
        self._color = color
        self._generate_surface()

    @property
    def size(self) -> tuple[int, int]:
        return self._size
    @size.setter
    def size(self, size: tuple[int, int]) -> None:
        self._size = size
        self._generate_surface()

    @property
    def texture(self) -> str | None:
        return self._texture
    @texture.setter
    def texture(self, texture: str | None) -> None:
        self._texture = texture
        self._generate_surface()

    def _setup_button(self) -> None:
        self._generate_surface()

        self.text.aligment_surface_size = self.surface.get_size()
        self.box = self.get_box_by_surface()

        self.app.add_entity(self.text)

        print(self.text.position)

        self.add_callback(self.text.EVENT_SIZE_CHANGED, self._on_text_size_changed)

        self.app.add_event(self.EVENT_PRESSED)
        self.app.add_event(self.EVENT_JUST_PRESSED)

    def _on_text_size_changed(self) -> None:
        self.text.update_aligment()

    def _generate_surface(self) -> None:
        if self._texture:
            if self._initialized:
                self.surface = self.app.asset_manager.get_image(self._texture)
        else:
            self.surface = pygame.Surface(self._size)
            self.surface.fill(self._color)

        self.text.aligment_surface_size = self.surface.get_size()
        self.box = self.get_box_by_surface()

    def update(self) -> None:
        if self.screen_collide_point(self.app.mouse_position) and (self.visible or (not self._visible_for_pressing)):
            if self.app.just_pressed_mouse_buttons[self.app.LMB]:
                self.app.trigger_event(self.EVENT_JUST_PRESSED, None)
            if self.app.pressed_mouse_buttons[self.app.LMB]:
                self.app.trigger_event(self.EVENT_PRESSED, None)