from dataclasses import dataclass


@dataclass
class Player:
    x: float
    y: float
    dir_x: float
    dir_y: float
    plane_x: float
    plane_y: float


@dataclass
class Scene:
    map_grid: list[str]
    textures: dict[str, str]
    floor_color: tuple[int, int, int]
    ceiling_color: tuple[int, int, int]
    player: Player
