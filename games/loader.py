"""Charge tous les modules de jeux dans le registre.

Importez ce module une fois au démarrage pour remplir `game_registry`.
Chaque module, à l'import, enregistre automatiquement ses jeux.
"""

from __future__ import annotations

from games.registry import game_registry

# Import des modules de jeux (effet de bord : enregistrement)
import games.board_games  # noqa: F401
import games.dice_games  # noqa: F401
import games.card_games  # noqa: F401
import games.word_games  # noqa: F401
import games.guessing_games  # noqa: F401
import games.quiz_games  # noqa: F401
import games.party_games  # noqa: F401
import games.riddle_games  # noqa: F401
import games.math_games  # noqa: F401
import games.utility_games  # noqa: F401
import games.reaction_games  # noqa: F401
import games.quiz_games_extra  # noqa: F401
import games.extra_games  # noqa: F401
import games.classic_games  # noqa: F401
import games.more_games  # noqa: F401
import games.final_games  # noqa: F401


__all__ = ["game_registry"]
