from dataclasses import dataclass
from math import floor, inf


@dataclass
class RayHit:
    distance: float
    side: int
    map_x: int
    map_y: int
    wall_facing: str
    wall_x: float


def cast_ray(
    map_grid: list[str],
    pos_x: float,
    pos_y: float,
    ray_dir_x: float,
    ray_dir_y: float,
) -> RayHit:
    if not map_grid:
        raise ValueError("Map is empty.")

    if ray_dir_x == 0 and ray_dir_y == 0:
        raise ValueError("Ray direction cannot be zero.")

    map_x = int(pos_x)
    map_y = int(pos_y)

    if not (0 <= map_y < len(map_grid)):
        raise ValueError("Player position is outside the map.")

    if not (0 <= map_x < len(map_grid[map_y])):
        raise ValueError("Player position is outside the map.")

    if map_grid[map_y][map_x] != "0":
        raise ValueError("Player must start inside an empty cell.")

    map_width = max(len(row) for row in map_grid)
    map_height = len(map_grid)
    max_steps = 2 * (map_width + map_height)

    delta_x = inf if ray_dir_x == 0 else abs(1.0 / ray_dir_x)
    delta_y = inf if ray_dir_y == 0 else abs(1.0 / ray_dir_y)

    if ray_dir_x < 0:
        step_x = -1
        side_x = (pos_x - map_x) * delta_x
    else:
        step_x = 1
        side_x = (map_x + 1.0 - pos_x) * delta_x

    if ray_dir_y < 0:
        step_y = -1
        side_y = (pos_y - map_y) * delta_y
    else:
        step_y = 1
        side_y = (map_y + 1.0 - pos_y) * delta_y

    side = 0

    for _ in range(max_steps):
        if side_x < side_y:
            side_x += delta_x
            map_x += step_x
            side = 0
        else:
            side_y += delta_y
            map_y += step_y
            side = 1

        if not (0 <= map_y < map_height):
            raise ValueError("Ray left the map.")

        if not (0 <= map_x < len(map_grid[map_y])):
            raise ValueError("Ray left the map.")

        if map_grid[map_y][map_x] != "0":
            break
    else:
        raise ValueError("Ray exceeded the maximum number of steps.")

    if side == 0:
        distance = (map_x - pos_x + (1 - step_x) / 2) / ray_dir_x
        hit_position = pos_y + distance * ray_dir_y
        wall_facing = "EA" if ray_dir_x > 0 else "WE"
    else:
        distance = (map_y - pos_y + (1 - step_y) / 2) / ray_dir_y
        hit_position = pos_x + distance * ray_dir_x
        wall_facing = "SO" if ray_dir_y > 0 else "NO"

    wall_x = hit_position - floor(hit_position)

    return RayHit(
        distance=max(distance, 0.0001),
        side=side,
        map_x=map_x,
        map_y=map_y,
        wall_facing=wall_facing,
        wall_x=wall_x,
    )