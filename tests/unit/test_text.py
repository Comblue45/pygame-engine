
import pygame
import pytest
from unittest.mock import MagicMock, patch

from gui.text import Text
from gui.widget import GUIWidget


# --------------------------------------------------
# Fixtures
# --------------------------------------------------

# @pytest.fixture(autouse=True)
# def init_pygame_font():
#     pygame.font.init()


@pytest.fixture
def mock_guiwidget_init(monkeypatch):
    def fake_init(self, *args, **kwargs):
        self.EVENT_NAME = "GUIWidget"
        self._on_ready = []
        self._initialized = False
        self.surface = None
        self.local_position = pygame.Vector2(0, 0)

    monkeypatch.setattr(GUIWidget, "__init__", fake_init)


@pytest.fixture
def text_widget(mock_guiwidget_init):
    widget = Text()

    widget._initialized = True
    widget.app = MagicMock()
    widget.surface = None # type: ignore
    widget._font = None

    return widget


# --------------------------------------------------
# Initialization
# --------------------------------------------------

def test_init_default_values(mock_guiwidget_init):
    widget = Text()

    assert widget.text == "Text"
    assert widget.color == "white"
    assert widget.size == 50
    assert widget.background_color is None
    assert widget._font_type is None
    assert widget._font is None


def test_init_custom_values(mock_guiwidget_init):
    widget = Text(
        text="Hello",
        color=(255, 0, 0),
        background_color=(0, 0, 0),
        size=30,
        font_type="my_font"
    )

    assert widget.text == "Hello"
    assert widget.color == (255, 0, 0)
    assert widget.background_color == (0, 0, 0)
    assert widget.size == 30
    assert widget._font_type == "my_font"


def test_init_registers_setup_callback(mock_guiwidget_init):
    widget = Text()

    assert widget._setup_text in widget._on_ready


def test_init_creates_size_changed_event_name(mock_guiwidget_init):
    widget = Text()

    assert widget.EVENT_SIZE_CHANGED == "GUIWidget:size_changed"


# --------------------------------------------------
# _update_font
# --------------------------------------------------

def test_update_font_does_nothing_when_not_initialized(text_widget):
    text_widget._initialized = False

    with patch("gui.text.pygame.font.Font") as font:
        text_widget._update_font()

    font.assert_not_called()
    text_widget.app.trigger_event.assert_not_called()


def test_update_font_uses_default_font(text_widget):
    with patch("gui.text.pygame.font.Font") as font:
        text_widget._update_font()

    font.assert_called_once_with(None, 50)


def test_update_font_uses_asset_manager_font(text_widget):
    text_widget._font_type = "my_font"
    text_widget.app.asset_manager.get_font.return_value = "assets/font.ttf"

    with patch("gui.text.pygame.font.Font") as font:
        text_widget._update_font()

    text_widget.app.asset_manager.get_font.assert_called_once_with("my_font")
    font.assert_called_once_with("assets/font.ttf", 50)


def test_update_font_triggers_size_changed_event(text_widget):
    with patch("gui.text.pygame.font.Font"):
        text_widget._update_font()

    text_widget.app.trigger_event.assert_called_once_with(
        text_widget.EVENT_SIZE_CHANGED,
        None
    )


# --------------------------------------------------
# _update_surface
# --------------------------------------------------

def test_update_surface_does_nothing_without_font(text_widget):
    text_widget._font = None

    text_widget._update_surface()

    assert text_widget.surface is None


def test_update_surface_renders_text(text_widget):
    font = MagicMock()
    rendered_surface = pygame.Surface((100, 30))
    font.render.return_value = rendered_surface
    text_widget._font = font

    text_widget._update_surface()

    font.render.assert_called_once_with(
        "Text",
        False,
        "white",
        None
    )

    assert text_widget.surface is rendered_surface


# --------------------------------------------------
# Text property
# --------------------------------------------------

def test_text_getter(text_widget):
    assert text_widget.text == "Text"


def test_text_setter_updates_value(text_widget):
    text_widget.text = "Hello"

    assert text_widget.text == "Hello"


def test_text_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.text = "Hello"

    text_widget._font.render.assert_called_once_with(
        "Hello",
        False,
        "white",
        None
    )


# --------------------------------------------------
# Color property
# --------------------------------------------------

def test_color_getter(text_widget):
    assert text_widget.color == "white"


def test_color_setter_updates_value(text_widget):
    text_widget.color = (255, 0, 0)

    assert text_widget.color == (255, 0, 0)


def test_color_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.color = (255, 0, 0)

    text_widget._font.render.assert_called_once_with(
        "Text",
        False,
        (255, 0, 0),
        None
    )


# --------------------------------------------------
# Size property
# --------------------------------------------------

def test_size_getter(text_widget):
    assert text_widget.size == 50


def test_size_setter_updates_value(text_widget):
    with patch("gui.text.pygame.font.Font"):
        text_widget.size = 25

    assert text_widget.size == 25


def test_size_setter_updates_font(text_widget):
    with patch("gui.text.pygame.font.Font") as font:
        text_widget.size = 25

    font.assert_called_once_with(None, 25)


def test_size_setter_triggers_size_changed_event(text_widget):
    with patch("gui.text.pygame.font.Font"):
        text_widget.size = 25

    text_widget.app.trigger_event.assert_called_once_with(
        text_widget.EVENT_SIZE_CHANGED,
        None
    )


# --------------------------------------------------
# Background color property
# --------------------------------------------------

def test_background_color_getter(text_widget):
    assert text_widget.background_color is None


def test_background_color_setter_updates_value(text_widget):
    text_widget.background_color = (0, 0, 0)

    assert text_widget.background_color == (0, 0, 0)


def test_background_color_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.background_color = (0, 0, 0)

    text_widget._font.render.assert_called_once_with(
        "Text",
        False,
        "white",
        (0, 0, 0)
    )


# --------------------------------------------------
# _setup_text
# --------------------------------------------------

def test_setup_text_updates_font_and_surface(text_widget):
    with patch.object(text_widget, "_update_font") as update_font, \
         patch.object(text_widget, "_update_surface") as update_surface:

        text_widget._setup_text()

    update_font.assert_called_once()
    update_surface.assert_called_once()


def test_setup_text_registers_size_changed_event(text_widget):
    with patch.object(text_widget, "_update_font"), \
         patch.object(text_widget, "_update_surface"):

        text_widget._setup_text()

    text_widget.app.add_event.assert_called_once_with(
        text_widget.EVENT_SIZE_CHANGED
    )
