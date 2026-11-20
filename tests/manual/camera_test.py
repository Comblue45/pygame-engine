import pygame

from engine.core.application import Application
from engine.core.entity import Entity
from engine.core.camera import Camera

def main() -> None:
    def player_update() -> None:
        if player.app.pressed_keys[pygame.K_d]: player.position += pygame.Vector2(300,0) * player.app.delta_time
        if player.app.pressed_keys[pygame.K_a]: player.position += pygame.Vector2(-300,0) * player.app.delta_time
        if player.app.pressed_keys[pygame.K_w]: player.position += pygame.Vector2(0,-300) * player.app.delta_time
        if player.app.pressed_keys[pygame.K_s]: player.position += pygame.Vector2(0,300) * player.app.delta_time

        # if player.app.pressed_keys[pygame.K_g]: player.surface = player_surface

        if player.app.pressed_keys[pygame.K_f]:
            old_world_position = camera.world_position
            camera.set_parent(None)
            camera.world_position = old_world_position
        if player.app.pressed_keys[pygame.K_r]:
            camera.set_parent(player)
            camera.center_to_parent_and_window()

        if player.app.pressed_keys[pygame.K_ESCAPE]: app.quit_application()

    camera = Camera()

    box_surface = pygame.Surface((100,100))
    box_surface.fill("blue")
    box = Entity(surface=box_surface, position=pygame.Vector2(100,100))

    player_surface = pygame.Surface((100,100))
    player_surface.fill("red")
    player = Entity(surface=player_surface, children=[camera])
    player.update = player_update

    app = Application(starting_scene=[camera, box, player], window_size=(800, 600), title="Camera Test")

    camera.center_to_parent_and_window()

    app.start()

if __name__ == "__main__":
    main()