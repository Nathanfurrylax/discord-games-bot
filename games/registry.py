"""Registre global des jeux. Chaque module de jeux enregistre ses jeux ici."""

from __future__ import annotations

from typing import Dict, List, Optional

from games.base import Game


class GameRegistry:
    def __init__(self) -> None:
        self._games: Dict[str, Game] = {}
        self._by_category: Dict[str, List[Game]] = {}

    def register(self, game: Game) -> Game:
        key = game.name
        self._games[key] = game
        self._by_category.setdefault(game.category, []).append(game)
        return game

    def get(self, name: str) -> Optional[Game]:
        name = name.strip().lower().replace(" ", "")
        if name in self._games:
            return self._games[name]
        for game in self._games.values():
            if game.matches(name):
                return game
        return None

    @property
    def all(self) -> List[Game]:
        return list(self._games.values())

    @property
    def categories(self) -> List[str]:
        return list(self._by_category.keys())

    def by_category(self, category: str) -> List[Game]:
        return self._by_category.get(category, [])

    def __len__(self) -> int:
        return len(self._games)


game_registry = GameRegistry()
