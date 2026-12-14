from pathlib import Path

import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene

VALID_MAP = [
    "11111",
    "10001",
    "10N01",
    "10001",
    "11111",
]


def make_scene(tmp_path: Path, rows: list[str] | None = None) -> Path:
    lines = []

    for name in ("NO", "SO", "WE", "EA"):
        texture = tmp_path / f"{name}.png"
        texture.touch()
        lines.append(f"{name} {texture}")

    lines.extend(["F 60,60,70", "C 150,190,230"])

    if rows is not None:
        lines.extend(rows)

    path = tmp_path / "test.cub"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def test_valid_scene(tmp_path: Path) -> None:
    scene = parse_scene(make_scene(tmp_path, VALID_MAP))

    assert scene.map_grid[2][2] == "0"
    assert scene.player.x == 2.5
    assert scene.player.y == 2.5
    assert scene.player.dir_x == 0.0
    assert scene.player.dir_y == -1.0
    assert scene.floor_color == (60, 60, 70)
    assert scene.ceiling_color == (150, 190, 230)


def test_missing_map(tmp_path: Path) -> None:
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path))


def test_missing_player(tmp_path: Path) -> None:
    rows = ["11111", "10001", "10001", "10001", "11111"]
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path, rows))


def test_multiple_players(tmp_path: Path) -> None:
    rows = ["11111", "1N001", "10S01", "10001", "11111"]
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path, rows))


def test_player_on_edge(tmp_path: Path) -> None:
    rows = ["11111", "10001", "N0001", "10001", "11111"]
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path, rows))


def test_map_adjacent_to_space(tmp_path: Path) -> None:
    rows = ["11111", "1N001", "10 01", "10001", "11111"]
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path, rows))


@pytest.mark.parametrize(
    "color",
    ["1,2", "1,2,3,4", "a,2,3", "-1,2,3", "256,2,3", "1.5,2,3"],
)
def test_invalid_color(tmp_path: Path, color: str) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    path.write_text(
        content.replace("F 60,60,70", f"F {color}"),
        encoding="utf-8",
    )

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_duplicate_texture(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("F 60,60,70", "NO duplicate.png\nF 60,60,70")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_missing_texture_definition(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = "\n".join(
        line for line in content.splitlines() if not line.startswith("EA ")
    )
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_missing_color(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("C 150,190,230\n", "")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_invalid_texture_extension(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("NO ", "NO ", 1)
    content = content.replace(".png", ".jpg", 1)
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_missing_texture_file(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    first_texture = next(
        line for line in content.splitlines() if line.startswith("NO ")
    )
    content = content.replace(first_texture, f"NO {tmp_path / 'missing.png'}")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_invalid_map_character(tmp_path: Path) -> None:
    rows = ["11111", "1N001", "10021", "10001", "11111"]
    with pytest.raises(SceneFormatError):
        parse_scene(make_scene(tmp_path, rows))


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        ("N", (0.0, -1.0)),
        ("S", (0.0, 1.0)),
        ("E", (1.0, 0.0)),
        ("W", (-1.0, 0.0)),
    ],
)
def test_player_direction(
    tmp_path: Path,
    direction: str,
    expected: tuple[float, float],
) -> None:
    rows = ["11111", "10001", f"10{direction}01", "10001", "11111"]
    scene = parse_scene(make_scene(tmp_path, rows))

    assert (scene.player.dir_x, scene.player.dir_y) == expected


def test_duplicate_color(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("C 150,190,230", "F 10,20,30\nC 150,190,230")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_unknown_element(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("F 60,60,70", "XX unknown\nF 60,60,70")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)


def test_empty_line_inside_map(tmp_path: Path) -> None:
    path = make_scene(tmp_path, VALID_MAP)
    content = path.read_text(encoding="utf-8")
    content = content.replace("10001\n11111", "10001\n\n11111")
    path.write_text(content, encoding="utf-8")

    with pytest.raises(SceneFormatError):
        parse_scene(path)