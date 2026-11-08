import pygame
import pytest
from unittest.mock import MagicMock, patch

from gui.text import Text
from gui.widget import GUIWidget


@pytest.fixture
def mock_guiwidget_init(monkeypatch):
    """Isolate Text tests from Entity/Application initialization."""
    def fake_init(self, *args, **kwargs):
        self.EVENT_NAME = "GUIWidget"
        self._on_ready = []
        self._initialized = False
        self.surface = None
        self.position = pygame.Vector2(0, 0)
        self.local_position = pygame.Vector2(0, 0)

        # GUIWidget alignment state used by _update_position_by_aligment().
        self._aligment = (0, 0)
        self._aligment_surface_size = (800, 600)

    monkeypatch.setattr(GUIWidget, "__init__", fake_init)


@pytest.fixture
def text_widget(mock_guiwidget_init):
    widget = Text()
    widget._initialized = True
    widget.app = MagicMock()
    widget.surface = None # type: ignore
    widget._font = None
    return widget


# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------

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
        font_type="my_font",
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


# ---------------------------------------------------------------------------
# Font handling
# ---------------------------------------------------------------------------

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


def test_update_font_stores_created_font(text_widget):
    created_font = MagicMock()

    with patch("gui.text.pygame.font.Font", return_value=created_font):
        text_widget._update_font()

    assert text_widget._font is created_font


def test_update_font_triggers_size_changed_event(text_widget):
    with patch("gui.text.pygame.font.Font"):
        text_widget._update_font()

    text_widget.app.trigger_event.assert_called_once_with(
        text_widget.EVENT_SIZE_CHANGED, None
    )


# ---------------------------------------------------------------------------
# Surface rendering
# ---------------------------------------------------------------------------

def test_update_surface_does_nothing_without_font(text_widget):
    text_widget._font = None
    original_surface = pygame.Surface((5, 5))
    text_widget.surface = original_surface

    text_widget._update_surface()

    assert text_widget.surface is original_surface


def test_update_surface_renders_text(text_widget):
    font = MagicMock()
    rendered_surface = pygame.Surface((100, 30))
    font.render.return_value = rendered_surface
    text_widget._font = font

    text_widget._update_surface()

    font.render.assert_called_once_with("Text", False, "white", None)
    assert text_widget.surface is rendered_surface


# ---------------------------------------------------------------------------
# Text property
# ---------------------------------------------------------------------------

def test_text_getter(text_widget):
    assert text_widget.text == "Text"


def test_text_setter_updates_value(text_widget):
    text_widget.text = "Hello"
    assert text_widget.text == "Hello"


def test_text_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.text = "Hello"

    text_widget._font.render.assert_called_once_with(
        "Hello", False, "white", None
    )


# ---------------------------------------------------------------------------
# Color property
# ---------------------------------------------------------------------------

def test_color_getter(text_widget):
    assert text_widget.color == "white"


def test_color_setter_updates_value(text_widget):
    text_widget.color = (255, 0, 0)
    assert text_widget.color == (255, 0, 0)


def test_color_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.color = (255, 0, 0)

    text_widget._font.render.assert_called_once_with(
        "Text", False, (255, 0, 0), None
    )


# ---------------------------------------------------------------------------
# Size property
# ---------------------------------------------------------------------------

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
        text_widget.EVENT_SIZE_CHANGED, None
    )


# ---------------------------------------------------------------------------
# Background color property
# ---------------------------------------------------------------------------

def test_background_color_getter(text_widget):
    assert text_widget.background_color is None


def test_background_color_setter_updates_value(text_widget):
    text_widget.background_color = (0, 0, 0)
    assert text_widget.background_color == (0, 0, 0)


def test_background_color_setter_updates_surface(text_widget):
    text_widget._font = MagicMock()

    text_widget.background_color = (0, 0, 0)

    text_widget._font.render.assert_called_once_with(
        "Text", False, "white", (0, 0, 0)
    )


# ---------------------------------------------------------------------------
# Setup lifecycle
# ---------------------------------------------------------------------------

def test_setup_text_registers_size_changed_event(text_widget):
    with patch.object(text_widget, "_update_font"), \
         patch.object(text_widget, "_update_surface"), \
         patch.object(text_widget, "_update_position_by_aligment"):

        text_widget._setup_text()

    text_widget.app.add_event.assert_called_once_with(
        text_widget.EVENT_SIZE_CHANGED
    )


def test_setup_text_updates_font_surface_and_alignment(text_widget):
    with patch.object(text_widget, "_update_font") as update_font, \
         patch.object(text_widget, "_update_surface") as update_surface, \
         patch.object(
             text_widget, "_update_position_by_aligment"
         ) as update_alignment:

        text_widget._setup_text()

    update_font.assert_called_once_with()
    update_surface.assert_called_once_with()
    update_alignment.assert_called_once_with()


def test_setup_text_registers_event_before_updating_font(text_widget):
    call_order = []
    text_widget.app.add_event.side_effect = (
        lambda event_name: call_order.append(("add_event", event_name))
    )

    with patch.object(
        text_widget, "_update_font",
        side_effect=lambda: call_order.append(("update_font",)),
    ), patch.object(
        text_widget, "_update_surface",
        side_effect=lambda: call_order.append(("update_surface",)),
    ), patch.object(
        text_widget, "_update_position_by_aligment",
        side_effect=lambda: call_order.append(("update_alignment",)),
    ):
        text_widget._setup_text()

    assert call_order == [
        ("add_event", text_widget.EVENT_SIZE_CHANGED),
        ("update_font",),
        ("update_surface",),
        ("update_alignment",),
    ]


# ---------------------------------------------------------------------------
# Alignment integration
# ---------------------------------------------------------------------------

def test_setup_text_alignment_has_required_widget_state(text_widget):
    """The real alignment method must be safe after the mocked setup."""
    text_widget._aligment_surface_size = (800, 600)
    text_widget._aligment = (1, 1)
    text_widget.position = pygame.Vector2(0, 0)
    text_widget.surface = pygame.Surface((100, 40))

    # Should not raise AttributeError and should center the surface.
    text_widget._update_position_by_aligment()

    assert text_widget.position == pygame.Vector2(350, 280)


def test_alignment_is_recalculated_after_text_surface_is_rendered(text_widget):
    rendered_surface = pygame.Surface((120, 40))
    font = MagicMock()
    font.render.return_value = rendered_surface

    text_widget._font = font
    text_widget._aligment_surface_size = (800, 600)
    text_widget._aligment = (1, 1)

    text_widget._update_surface()
    text_widget._update_position_by_aligment()

    assert text_widget.surface is rendered_surface
    assert text_widget.position == pygame.Vector2(340, 280)
