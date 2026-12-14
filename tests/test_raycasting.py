import pytest

from cub3d.raycasting import cast_ray

MAP = [
    "11111",
    "10001",
    "10001",
    "10001",
    "11111",
]


def test_ray_hits_east_wall() -> None:
    hit = cast_ray(MAP, 2.5, 2.5, 1.0, 0.0)
    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 0
    assert hit.map_x == 4
    assert hit.map_y == 2


def test_ray_hits_west_wall() -> None:
    hit = cast_ray(MAP, 2.5, 2.5, -1.0, 0.0)
    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 0
    assert hit.map_x == 0
    assert hit.map_y == 2


def test_ray_hits_south_wall() -> None:
    hit = cast_ray(MAP, 2.5, 2.5, 0.0, 1.0)
    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 1
    assert hit.map_x == 2
    assert hit.map_y == 4


def test_ray_hits_north_wall() -> None:
    hit = cast_ray(MAP, 2.5, 2.5, 0.0, -1.0)
    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 1
    assert hit.map_x == 2
    assert hit.map_y == 0


def test_ray_hits_diagonal_wall() -> None:
    hit = cast_ray(MAP, 2.5, 2.5, 1.0, 1.0)
    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 1
    assert hit.map_x == 3
    assert hit.map_y == 4


def test_zero_direction_raises_error() -> None:
    with pytest.raises(ValueError):
        cast_ray(MAP, 2.5, 2.5, 0.0, 0.0)


def test_empty_map_raises_error() -> None:
    with pytest.raises(ValueError):
        cast_ray([], 2.5, 2.5, 1.0, 0.0)


def test_player_outside_map_raises_error() -> None:
    with pytest.raises(ValueError):
        cast_ray(MAP, 10.0, 2.5, 1.0, 0.0)


def test_player_inside_wall_raises_error() -> None:
    with pytest.raises(ValueError):
        cast_ray(MAP, 0.5, 0.5, 1.0, 0.0)


def test_ray_outside_map_raises_error() -> None:
    open_map = [
        "00000",
        "00000",
        "00000",
    ]
    with pytest.raises(ValueError):
        cast_ray(open_map, 2.5, 1.5, 1.0, 0.0)


def test_ray_hits_wall_from_non_center_position() -> None:
    hit = cast_ray(MAP, 1.5, 2.5, 1.0, 0.0)
    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 0
    assert hit.map_x == 4
    assert hit.map_y == 2