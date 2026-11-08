import pygame
from unittest.mock import MagicMock

import pytest

from gui.button import Button
from gui.widget import GUIWidget


@pytest.fixture
def mock_guiwidget_init(monkeypatch):
    def fake_init(self, *args, **kwargs):
        self.EVENT_NAME = "Button"
        self._on_ready = []
        self._initialized = False
        self.surface = pygame.Surface((300, 100))

        self.app = MagicMock()
        self.app.LMB = 0
        self.app.mouse_position = pygame.Vector2(0, 0)

        self.add_callback = MagicMock()
        self.screen_collide_point = MagicMock(return_value=False)
        self.get_box_by_surface = MagicMock(return_value="test_box")

    monkeypatch.setattr(GUIWidget, "__init__", fake_init)


@pytest.fixture
def text_mock():
    text = MagicMock()
    text.EVENT_SIZE_CHANGED = "Text:size_changed"
    return text


@pytest.fixture
def button(mock_guiwidget_init, text_mock):
    return Button(text=text_mock)


# --------------------------------------------------
# Initialization
# --------------------------------------------------

def test_init_sets_text(button, text_mock):
    assert button.text is text_mock


def test_init_sets_default_values(button):
    assert button.texture is None
    assert button.color == "red"
    assert button.size == (300, 100)


def test_init_sets_custom_values(mock_guiwidget_init, text_mock):
    button = Button(
        text=text_mock,
        texture="button.png",
        color="blue",
        size=(200, 80),
    )

    assert button.texture == "button.png"
    assert button.color == "blue"
    assert button.size == (200, 80)


def test_init_creates_box(button):
    assert button.box == "test_box"


def test_init_sets_text_parent(button, text_mock):
    text_mock.set_parent.assert_called_once_with(button)


def test_init_sets_text_alignment_surface_size(button, text_mock):
    assert text_mock.aligment_surface_size == button.surface.get_size()


def test_init_registers_setup_callback(button):
    assert button._setup_button in button._on_ready


def test_init_creates_pressed_event_name(button):
    assert button.EVENT_PRESSED == "Button:pressed"


def test_init_creates_just_pressed_event_name(button):
    assert button.EVENT_JUST_PRESSED == "Button:just-pressed"


# --------------------------------------------------
# Color property
# --------------------------------------------------

def test_color_getter(button):
    assert button.color == "red"


def test_color_setter_updates_value(button):
    button.color = "blue"

    assert button.color == "blue"


def test_color_setter_generates_surface(button, monkeypatch):
    generate_surface = MagicMock()
    monkeypatch.setattr(button, "_generate_surface", generate_surface)

    button.color = "blue"

    generate_surface.assert_called_once_with()


def test_color_setter_updates_surface_color(button):
    button.color = (0, 255, 0)

    assert button.surface.get_at((0, 0))[:3] == (0, 255, 0)


# --------------------------------------------------
# Size property
# --------------------------------------------------

def test_size_getter(button):
    assert button.size == (300, 100)


def test_size_setter_updates_value(button):
    button.size = (200, 80)

    assert button.size == (200, 80)


def test_size_setter_generates_surface(button, monkeypatch):
    generate_surface = MagicMock()
    monkeypatch.setattr(button, "_generate_surface", generate_surface)

    button.size = (200, 80)

    generate_surface.assert_called_once_with()


def test_size_setter_updates_surface_dimensions(button):
    button.size = (200, 80)

    assert button.surface.get_size() == (200, 80)


# --------------------------------------------------
# Texture property
# --------------------------------------------------

def test_texture_getter(button):
    assert button.texture is None


def test_texture_setter_updates_value(button):
    button.texture = "new_texture.png"

    assert button.texture == "new_texture.png"


def test_texture_setter_generates_surface(button, monkeypatch):
    generate_surface = MagicMock()
    monkeypatch.setattr(button, "_generate_surface", generate_surface)

    button.texture = "new_texture.png"

    generate_surface.assert_called_once_with()


# --------------------------------------------------
# Surface generation
# --------------------------------------------------

def test_generate_surface_without_texture_creates_surface(button):
    button._generate_surface()

    assert isinstance(button.surface, pygame.Surface)


def test_generate_surface_without_texture_uses_configured_size(button):
    button.size = (200, 80)

    assert button.surface.get_size() == (200, 80)


def test_generate_surface_without_texture_fills_color(button):
    button.color = (0, 255, 0)

    assert button.surface.get_at((0, 0))[:3] == (0, 255, 0)


def test_generate_surface_with_texture_loads_image(button):
    button._texture = "button.png"
    button._initialized = True

    image = pygame.Surface((50, 50))
    button.app.asset_manager.get_image.return_value = image

    button._generate_surface()

    button.app.asset_manager.get_image.assert_called_once_with(
        "button.png"
    )
    assert button.surface is image


def test_generate_surface_with_texture_before_initialization(button):
    original_surface = button.surface
    button._texture = "button.png"
    button._initialized = False

    button._generate_surface()

    button.app.asset_manager.get_image.assert_not_called()
    assert button.surface is original_surface


# --------------------------------------------------
# Setup
# --------------------------------------------------

def test_setup_button_generates_surface(button, monkeypatch):
    generate_surface = MagicMock()
    monkeypatch.setattr(button, "_generate_surface", generate_surface)

    button._setup_button()

    generate_surface.assert_called_once_with()


def test_setup_button_registers_text_size_callback(button):
    button._setup_button()

    button.add_callback.assert_called_once_with(
        button.text.EVENT_SIZE_CHANGED,
        button._on_text_size_changed,
    )


# --------------------------------------------------
# Text size changes
# --------------------------------------------------

def test_on_text_size_changed_updates_text_alignment(button):
    button._on_text_size_changed()

    button.text.update_aligment.assert_called_once_with()


# --------------------------------------------------
# Update and mouse interaction
# --------------------------------------------------

def test_update_does_not_trigger_events_outside_button(button, monkeypatch):
    monkeypatch.setattr(button, "screen_collide_point", lambda pos: False)

    button.app.just_pressed_mouse_buttons = (True, False, False)
    button.app.pressed_mouse_buttons = (True, False, False)

    button.update()

    button.app.trigger_event.assert_not_called()


def test_update_checks_mouse_position(button):
    mouse_position = pygame.Vector2(100, 200)
    button.app.mouse_position = mouse_position

    button.update()

    button.screen_collide_point.assert_called_once_with(mouse_position)


def test_update_triggers_just_pressed_event(button, monkeypatch):
    monkeypatch.setattr(button, "screen_collide_point", lambda pos: True)

    button.app.just_pressed_mouse_buttons = (True, False, False)
    button.app.pressed_mouse_buttons = (False, False, False)

    button.update()

    button.app.trigger_event.assert_called_once_with(
        button.EVENT_JUST_PRESSED,
        None,
    )


def test_update_triggers_pressed_event(button, monkeypatch):
    monkeypatch.setattr(button, "screen_collide_point", lambda pos: True)

    button.app.just_pressed_mouse_buttons = (False, False, False)
    button.app.pressed_mouse_buttons = (True, False, False)

    button.update()

    button.app.trigger_event.assert_called_once_with(
        button.EVENT_PRESSED,
        None,
    )


def test_update_triggers_both_events(button, monkeypatch):
    monkeypatch.setattr(button, "screen_collide_point", lambda pos: True)

    button.app.just_pressed_mouse_buttons = (True, False, False)
    button.app.pressed_mouse_buttons = (True, False, False)

    button.update()

    assert button.app.trigger_event.call_count == 2

    button.app.trigger_event.assert_any_call(
        button.EVENT_JUST_PRESSED,
        None,
    )
    button.app.trigger_event.assert_any_call(
        button.EVENT_PRESSED,
        None,
    )
