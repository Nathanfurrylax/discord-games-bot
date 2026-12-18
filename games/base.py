"""Base du framework de jeux."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional

import discord


class GameError(Exception):
    """Erreur métier levée par un jeu (message affiché à l'utilisateur)."""


@dataclass
class Game:
    """Modèle d'un mini-jeu.

    - name : identifiant unique (sans accents, minuscules).
    - title : nom lisible du jeu.
    - category : catégorie (Plateau, Dés, Cartes, Mots, Quiz, Réflexe, Fête...).
    - description : courte description affichée dans /games.
    - play : fonction async `async def play(ctx, *args) -> None` qui exécute le jeu.
    - min_players / max_players : nombre de joueurs requis.
    - aliases : alias de commande (ex : "tictactoe", "tictac").
    - duration : durée approximative (ex : "2 min").
    """

    name: str
    title: str
    category: str
    description: str
    play: Callable
    min_players: int = 1
    max_players: int = 1
    aliases: List[str] = field(default_factory=list)
    duration: str = "court"
    requires_min_players: bool = True

    def matches(self, command: str) -> bool:
        command = command.strip().lower().replace(" ", "")
        if command == self.name:
            return True
        for a in self.aliases:
            if command == a.replace(" ", "").lower():
                return True
        return False

    @property
    def command_name(self) -> str:
        return self.name.replace(" ", "_")


def embed_for(game: Game, ctx, description: str, **kw) -> discord.Embed:
    """Petit helper pour construire un embed cohérent pour un jeu."""
    embed = discord.Embed(title=f"🎮 {game.title}", description=description, **kw)
    embed.set_footer(text=f"{game.category} · {game.duration}")
    return embed
