from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class ActionKey:
    key: int
    mode: str

class InputModes:
    MODE_PRESSED = "pressed"
    MODE_JUST_PRESSED = "just-pressed"
    MODE_JUST_RELEASED = "just-released"

    MODE_MOUSE_PRESSED = "mouse-pressed"
    MODE_MOUSE_JUST_PRESSED = "mosue-just-pressed"
    MODE_MOUSE_JUST_RELEASED = "mosue-just-released"