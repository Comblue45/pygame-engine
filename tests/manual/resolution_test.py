
import pygame
from engine.core.entity import Entity

pygame.init()

# Window setup
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Entity Collision Resolution Test")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 24)

# Colors
BACKGROUND = (30, 30, 35)
PLAYER_COLOR = (60, 180, 255)
WALL_COLOR = (220, 80, 80)
TEXT_COLOR = (240, 240, 240)
OFFSET_COLOR = (255, 220, 50)

# Entities
player = Entity(
    position=pygame.Vector2(100, 250),
    box=(50, 50),
    shape_offset=pygame.Vector2(0, 0)
)

wall = Entity(
    position=pygame.Vector2(450, 200),
    box=(50, 200),
    shape_offset=pygame.Vector2(0, 0)
)

speed = 250
offset_speed = 100
running = True

collided_x = False
collided_y = False

while running:
    dt = clock.tick(60) / 1000

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                player.position = pygame.Vector2(100, 250)
                player.shape_offset = pygame.Vector2(0, 0)

                collided_x = False
                collided_y = False
            if event.key == pygame.K_ESCAPE:
                running = False

    # Keyboard input
    keys = pygame.key.get_pressed()

    movement = pygame.Vector2(0, 0)
    offset_movement = pygame.Vector2(0, 0)

    # Player movement
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        movement.x -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        movement.x += 1
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        movement.y -= 1
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        movement.y += 1

    # Shape offset adjustment
    if keys[pygame.K_i]:
        offset_movement.x += 1
    if keys[pygame.K_k]:
        offset_movement.x -= 1
    if keys[pygame.K_l]:
        offset_movement.y += 1
    if keys[pygame.K_j]:
        offset_movement.y -= 1

    # Normalize player movement
    if movement.length_squared() > 0:
        movement = movement.normalize() * speed * dt

    # Apply offset changes
    player.shape_offset += offset_movement * offset_speed * dt

    # Reset collision state
    collided_x = False
    collided_y = False

    # X-axis movement and resolution
    player.position.x += movement.x

    collided_x = player.collide(wall)

    if collided_x:
        player.resolve_collision_x(wall)

    # Y-axis movement and resolution
    player.position.y += movement.y

    collided_y = player.collide(wall)

    if collided_y:
        player.resolve_collision_y(wall)

    # Drawing
    screen.fill(BACKGROUND)

    # Wall collision box
    wall_rect = pygame.Rect(
        wall.collision_position.x,
        wall.collision_position.y,
        wall.width,
        wall.height
    )
    pygame.draw.rect(screen, WALL_COLOR, wall_rect)

    # Player collision box
    player_rect = pygame.Rect(
        player.collision_position.x,
        player.collision_position.y,
        player.width,
        player.height
    )
    pygame.draw.rect(screen, PLAYER_COLOR, player_rect)

    # Actual entity position
    entity_rect = pygame.Rect(
        player.position.x,
        player.position.y,
        player.width,
        player.height
    )
    pygame.draw.rect(screen, (255, 255, 255), entity_rect, 1)

    # Line showing entity origin to collision box origin
    if player.shape_offset.length_squared() > 0:
        pygame.draw.line(
            screen,
            OFFSET_COLOR,
            player.position,
            player.collision_position,
            2
        )

    # Debug information
    instructions = [
        "WASD / Arrows: Move player",
        "I / K: Increase / decrease X offset",
        "J / L: Decrease / increase Y offset",
        "R: Reset",
        "",
        f"Position: ({player.position.x:.1f}, {player.position.y:.1f})",
        f"Shape offset: ({player.shape_offset.x:.1f}, {player.shape_offset.y:.1f})",
        f"X Collision: {'YES' if collided_x else 'NO'}",
        f"Y Collision: {'YES' if collided_y else 'NO'}",
        f"Current overlap: {'YES' if player.collide(wall) else 'NO'}",
        "",
        "Blue = Player collision box",
        "Red = Wall collision box",
        "White = Entity bounds",
        "Yellow = Shape offset"
    ]

    for i, text in enumerate(instructions):
        rendered = font.render(text, True, TEXT_COLOR)
        screen.blit(rendered, (15, 15 + i * 25))

    pygame.display.flip()

pygame.quit()
