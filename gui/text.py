import pygame as pygame

from .widget import GUIWidget

class Text(GUIWidget):

    def __init__(
        self,
        text: str = "Text",
        color: tuple[int, int, int] | str = "white",
        background_color: tuple[int, int, int] | str | None = None,
        size: int = 50,
        font_type: str | None = None,
        *args,
        **kwargs
        ) -> None:
        super().__init__(*args, **kwargs)
        self._text = text
        self._color = color
        self._size = size
        self._background_color = background_color

        self._font_type = font_type

        self._font = None

        self.EVENT_SIZE_CHANGED = self.EVENT_NAME + ":size_changed"

        self._on_ready.append(self._setup_text)

    def _setup_text(self) -> None:
        self.app.add_event(self.EVENT_SIZE_CHANGED)

        self._update_font()
        self._update_surface()

        self._update_position_by_aligment()

    def _update_font(self) -> None:
        if not self._initialized:
            return

        font_type = None

        if self._font_type is not None:
            font_type = self.app.asset_manager.get_font(self._font_type)

        self._font = pygame.font.Font(font_type, self._size)

        self.app.trigger_event(self.EVENT_SIZE_CHANGED, None)

        self._update_position_by_aligment()

    def _update_surface(self) -> None:
        if self._font is not None:
            self.surface = self._font.render(self._text, False, self._color, self._background_color)

        self._update_position_by_aligment()

    @property
    def text(self) -> str:
        return self._text
    @text.setter
    def text(self, text: str) -> None:
        self._text = text
        self._update_surface()

    @property
    def color(self) -> tuple[int, int, int] | str:
        return self._color
    @color.setter
    def color(self, color: tuple[int, int, int] | str) -> None:
        self._color = color
        self._update_surface()

    @property
    def size(self) -> int:
        return self._size
    @size.setter
    def size(self, size: int) -> None:
        self._size = size
        self._update_font()

    @property
    def background_color(self) -> tuple[int, int, int] | str | None:
        return self._background_color
    @background_color.setter
    def background_color(self, background_color: tuple[int, int, int] | str | None) -> None:
        self._background_color = background_color
        self._update_surface()