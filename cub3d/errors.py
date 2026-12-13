class CubError(Exception):
    """Base exception for cub3D errors."""


class SceneFormatError(CubError):
    """Raised when a scene file has an invalid format."""
