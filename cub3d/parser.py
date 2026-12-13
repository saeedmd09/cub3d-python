from pathlib import Path

from cub3d.errors import SceneFormatError
from cub3d.scene import Player, Scene

REQUIRED_TEXTURES = ("NO", "SO", "WE", "EA")
OPTIONAL_TEXTURES = ("DO", "SP")
REQUIRED_COLORS = ("F", "C")
MAP_CHARS = set("10NSEW DX")


def _parse_color(value: str) -> tuple[int, int, int]:
    parts = value.split(",")
    if len(parts) != 3:
        raise SceneFormatError("Invalid color format")

    try:
        red, green, blue = (int(part.strip()) for part in parts)
    except ValueError as exc:
        raise SceneFormatError("Color values must be integers") from exc

    color = (red, green, blue)

    if any(component < 0 or component > 255 for component in color):
        raise SceneFormatError("Color values must be between 0 and 255")

    return color


def _resolve_texture(value: str, scene_dir: Path) -> str:
    path = Path(value)

    if path.suffix.lower() != ".png":
        raise SceneFormatError("Textures must be PNG files")

    candidates = [path, scene_dir / path]

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate.resolve())

    raise SceneFormatError(f"Texture file not found: {value}")


def _is_map_line(line: str) -> bool:
    return (
        bool(line)
        and any(char in "10NSEWDX" for char in line)
        and all(char in MAP_CHARS for char in line)
    )


def _validate_map(
    raw_map: list[str],
    textures: dict[str, str],
) -> tuple[list[str], Player]:
    if not raw_map:
        raise SceneFormatError("Map is empty")

    width = max(len(row) for row in raw_map)
    height = len(raw_map)

    grid = [row.ljust(width) for row in raw_map]
    allowed = set("10NSEW DX")
    players: list[tuple[int, int, str]] = []

    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if char not in allowed:
                raise SceneFormatError(f"Invalid map character: {char}")

            if char in "NSEW":
                players.append((x, y, char))

            if char == "D" and "DO" not in textures:
                raise SceneFormatError("Map contains D but DO texture is missing")

            if char == "X" and "SP" not in textures:
                raise SceneFormatError("Map contains X but SP texture is missing")

    if len(players) != 1:
        raise SceneFormatError("Map must contain exactly one player")

    walkable = set("0NSEWX")

    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if char not in walkable:
                continue

            if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                raise SceneFormatError("Walkable cell is on the map edge")

            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue

                    if grid[y + dy][x + dx] == " ":
                        raise SceneFormatError(
                            "Walkable cell is adjacent to empty space"
                        )

    x, y, direction = players[0]

    directions = {
        "N": (0.0, -1.0),
        "S": (0.0, 1.0),
        "E": (1.0, 0.0),
        "W": (-1.0, 0.0),
    }

    dir_x, dir_y = directions[direction]

    plane_x = -dir_y * 0.66
    plane_y = dir_x * 0.66

    mutable_grid = [list(row) for row in grid]
    mutable_grid[y][x] = "0"

    final_grid = ["".join(row) for row in mutable_grid]

    player = Player(
        x=x + 0.5,
        y=y + 0.5,
        dir_x=dir_x,
        dir_y=dir_y,
        plane_x=plane_x,
        plane_y=plane_y,
    )

    return final_grid, player


def parse_scene(filename: str | Path) -> Scene:
    scene_path = Path(filename)
    content = scene_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    textures: dict[str, str] = {}
    colors: dict[str, tuple[int, int, int]] = {}
    raw_map: list[str] = []
    map_started = False

    for index, line in enumerate(lines):
        if map_started:
            if not line.strip():
                remaining = lines[index + 1 :]
                if any(item.strip() for item in remaining):
                    raise SceneFormatError("Empty line inside map")
                break

            raw_map.append(line)
            continue

        if not line.strip():
            continue

        if len(textures) >= 4 and len(colors) == 2 and _is_map_line(line):
            map_started = True
            raw_map.append(line)
            continue

        parts = line.split(maxsplit=1)

        if len(parts) != 2:
            raise SceneFormatError(f"Invalid scene line: {line}")

        identifier, value = parts

        if identifier in REQUIRED_TEXTURES or identifier in OPTIONAL_TEXTURES:
            if identifier in textures:
                raise SceneFormatError(f"Duplicate element: {identifier}")

            textures[identifier] = _resolve_texture(
                value.strip(),
                scene_path.parent,
            )

        elif identifier in REQUIRED_COLORS:
            if identifier in colors:
                raise SceneFormatError(f"Duplicate element: {identifier}")

            colors[identifier] = _parse_color(value)

        else:
            raise SceneFormatError(f"Unknown element: {identifier}")

    for identifier in REQUIRED_TEXTURES:
        if identifier not in textures:
            raise SceneFormatError(f"Missing texture: {identifier}")

    for identifier in REQUIRED_COLORS:
        if identifier not in colors:
            raise SceneFormatError(f"Missing color: {identifier}")

    if not map_started:
        raise SceneFormatError("Map is missing")

    grid, player = _validate_map(raw_map, textures)

    return Scene(
        map_grid=grid,
        textures=textures,
        floor_color=colors["F"],
        ceiling_color=colors["C"],
        player=player,
    )
