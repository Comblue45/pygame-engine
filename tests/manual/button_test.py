import pygame

from core.application import Application
from gui.text import Text
from gui.button import Button


WINDOW_SIZE = (800, 600)
BUTTON_SIZE = (300, 100)


def on_just_pressed():
    print("[JUST PRESSED] Button wurde gerade gedrückt!")


def on_pressed():
    print("[PRESSED] Button wird gedrückt gehalten!")


button_text = Text(
    text="Klick mich!",
    color="white",
    size=35,
    layer=1,
    aligment=(1,1)
)

button = Button(
    text=button_text,
    color="red",
    size=BUTTON_SIZE,
    surface=pygame.Surface(BUTTON_SIZE),
    position=pygame.Vector2(250, 200),
    layer=0
)

button.add_callback(button.EVENT_JUST_PRESSED, on_just_pressed)
button.add_callback(button.EVENT_PRESSED, on_pressed)

scene = [
    button_text,
    button,
]

app = Application(
    title="Button Manual Test",
    window_size=WINDOW_SIZE,
    fps=60,
    starting_scene=scene,
)

app.start()