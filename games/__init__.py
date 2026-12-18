"""Package des jeux. Le registre centralise tous les mini-jeux."""

from games.registry import game_registry, GameRegistry
from games.loader import game_registry as _loaded_registry  # noqa: F401

__all__ = ["game_registry", "GameRegistry"]
