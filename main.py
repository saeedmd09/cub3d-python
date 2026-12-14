import sys

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene
from cub3d.renderer import run_game


def main() -> int:
    if len(sys.argv) != 2:
        print("Error: Usage: python main.py <file.cub>", file=sys.stderr)
        return 2

    try:
        scene = parse_scene(sys.argv[1])
        run_game(scene)
    except (OSError, SceneFormatError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())