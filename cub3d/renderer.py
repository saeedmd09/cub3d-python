from math import cos, sin
from typing import Any

import pygame

from cub3d.raycasting import cast_ray
from cub3d.scene import Scene

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 600
FPS = 60
MOVE_SPEED = 3.0
ROTATION_SPEED = 2.0
PLAYER_RADIUS = 0.2
TEXTURE_SIZE = 64


def is_walkable(scene: Scene, x: float, y: float) -> bool:
    map_x = int(x)
    map_y = int(y)

    if not (0 <= map_y < len(scene.map_grid)):
        return False

    if not (0 <= map_x < len(scene.map_grid[map_y])):
        return False

    return scene.map_grid[map_y][map_x] == "0"


def move_player(scene: Scene, dx: float, dy: float) -> None:
    player = scene.player

    check_x = player.x + dx
    if dx > 0:
        check_x += PLAYER_RADIUS
    elif dx < 0:
        check_x -= PLAYER_RADIUS

    if is_walkable(scene, check_x, player.y):
        player.x += dx

    check_y = player.y + dy
    if dy > 0:
        check_y += PLAYER_RADIUS
    elif dy < 0:
        check_y -= PLAYER_RADIUS

    if is_walkable(scene, player.x, check_y):
        player.y += dy


def rotate_player(scene: Scene, angle: float) -> None:
    player = scene.player
    old_dir_x = player.dir_x
    old_plane_x = player.plane_x

    player.dir_x = player.dir_x * cos(angle) - player.dir_y * sin(angle)
    player.dir_y = old_dir_x * sin(angle) + player.dir_y * cos(angle)

    player.plane_x = (
        player.plane_x * cos(angle) - player.plane_y * sin(angle)
    )
    player.plane_y = old_plane_x * sin(angle) + player.plane_y * cos(angle)


def load_textures(scene: Scene) -> dict[str, pygame.Surface]:
    textures: dict[str, pygame.Surface] = {}

    for direction in ("NO", "SO", "WE", "EA"):
        texture = pygame.image.load(scene.textures[direction]).convert()
        texture = pygame.transform.scale(
            texture,
            (TEXTURE_SIZE, TEXTURE_SIZE),
        )
        textures[direction] = texture

    return textures


def draw_wall(
    screen: Any,
    x: int,
    draw_start: int,
    line_height: int,
    wall_x: float,
    wall_facing: str,
    side: int,
    ray_dir_x: float,
    ray_dir_y: float,
    textures: dict[str, pygame.Surface],
) -> None:
    texture = textures[wall_facing]
    texture_x = int(wall_x * TEXTURE_SIZE)
    texture_x = max(0, min(TEXTURE_SIZE - 1, texture_x))

    if side == 0 and ray_dir_x > 0 or side == 1 and ray_dir_y < 0:
        texture_x = TEXTURE_SIZE - texture_x - 1

    column = texture.subsurface(
        (texture_x, 0, 1, TEXTURE_SIZE)
    )
    scaled_column = pygame.transform.scale(
        column,
        (1, max(1, line_height)),
    )

    screen.blit(scaled_column, (x, draw_start))


def run_game(scene: Scene) -> None:
    pygame.init()

    screen: Any = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    pygame.display.set_caption("cub3D")

    textures = load_textures(scene)
    clock = pygame.time.Clock()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT or event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            rotate_player(scene, -ROTATION_SPEED * dt)

        if keys[pygame.K_RIGHT]:
            rotate_player(scene, ROTATION_SPEED * dt)

        forward = 0.0
        strafe = 0.0

        if keys[pygame.K_w]:
            forward += 1.0
        if keys[pygame.K_s]:
            forward -= 1.0
        if keys[pygame.K_d]:
            strafe += 1.0
        if keys[pygame.K_a]:
            strafe -= 1.0

        move_x = (
            scene.player.dir_x * forward
            - scene.player.dir_y * strafe
        ) * MOVE_SPEED * dt

        move_y = (
            scene.player.dir_y * forward
            + scene.player.dir_x * strafe
        ) * MOVE_SPEED * dt
        move_player(scene, move_x, move_y)

        screen.fill(scene.ceiling_color)

        pygame.draw.rect(
            screen,
            scene.floor_color,
            (0, SCREEN_HEIGHT // 2, SCREEN_WIDTH, SCREEN_HEIGHT // 2),
        )

        for x in range(SCREEN_WIDTH):
            camera_x = 2.0 * x / SCREEN_WIDTH - 1.0

            ray_dir_x = (
                scene.player.dir_x + scene.player.plane_x * camera_x
            )
            ray_dir_y = (
                scene.player.dir_y + scene.player.plane_y * camera_x
            )

            hit = cast_ray(
                scene.map_grid,
                scene.player.x,
                scene.player.y,
                ray_dir_x,
                ray_dir_y,
            )

            line_height = int(SCREEN_HEIGHT / hit.distance)
            draw_start = SCREEN_HEIGHT // 2 - line_height // 2

            draw_wall(
                screen,
                x,
                draw_start,
                line_height,
                hit.wall_x,
                hit.wall_facing,
                hit.side,
                ray_dir_x,
                ray_dir_y,
                textures,
            )

        pygame.display.flip()
        pygame.display.set_caption(f"cub3D | FPS: {clock.get_fps():.1f}")

    pygame.quit()