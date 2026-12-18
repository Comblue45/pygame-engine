from pygame import Surface, Vector2

from ..core import Entity
from .spritesheet import Spritesheet

class AnimatedEntity(Entity):

    def __init__(self, frames: list[tuple[Surface, float]], loop: bool = True, running: bool = True, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if len(frames) == 0:
            raise ValueError("Frames must at least contain one frame")
        if any(duration <= 0 for _, duration in frames):
            raise ValueError("Frame durations must be greater than zero")

        self._SURFACE_INDEX = 0
        self._DURATION_INDEX = 1

        self._frames = frames
        self._running = running
        self.loop = loop

        self._current_frame_index = 0
        self._time_since_last_cycle = 0
        self._looped_once = False

        self.surface = self._current_frame_surface

    def before_update(self) -> None:
        super().before_update()
        if self._running and (self.loop or not self._looped_once):
            self._time_since_last_cycle += self.app.delta_time * 1000

            while self._time_since_last_cycle >= self._current_frame_duration:
                self._current_frame_index += 1

                self._current_frame_index %= len(self._frames)
                if (self._current_frame_index == 0) and (not self._looped_once):
                    self._looped_once = True

                self._time_since_last_cycle -= self._current_frame_duration

                self.surface = self._current_frame_surface

    @property
    def running(self) -> bool:
        return self._running

    @running.setter
    def running(self, running: bool) -> None:
        self._running = running
        self._looped_once = False

    @property
    def _current_frame_surface(self) -> Surface:
        return self._frames[self._current_frame_index][self._SURFACE_INDEX]

    @property
    def _current_frame_duration(self) -> float:
        return self._frames[self._current_frame_index][self._DURATION_INDEX]


    @classmethod
    def from_spritesheet(
        cls,
        spritesheet: Spritesheet,
        frames: list[tuple[int, int]],
        duration_per_frame: float | dict[int, float] = 50.0,
        loop: bool = True,
        running: bool = True,
        *args,
        **kwargs
    ) -> "AnimatedEntity":

        surface_frames = [spritesheet.get_sprite(pos) for pos in frames]

        if isinstance(duration_per_frame, dict):
            if not all(i in duration_per_frame for i in range(len(surface_frames))):
                raise ValueError("Missing duration for one or more frames")
            ds_frames = [(surface, duration_per_frame[i]) for i, surface in enumerate(surface_frames)]
        elif isinstance(duration_per_frame, (float)):
            ds_frames = [(surface, duration_per_frame) for surface in surface_frames]

        else:
            raise TypeError("duration_per_frame must be a number or dict")

        return cls(ds_frames, loop, running, *args, **kwargs)
