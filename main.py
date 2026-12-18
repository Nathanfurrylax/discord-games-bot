"""
Discord Games Bot — 100+ mini-jeux
Point d'entrée du bot.

Run :
    pip install -r requirements.txt
    python main.py

Note : les commandes slash sont synchronisées automatiquement au démarrage.
L'ensemble des jeux est disponible via la commande /games.
"""
import os
import sys

from dotenv import load_dotenv
import discord
from discord.ext import commands

from bot.client import GamesBot

load_dotenv()


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "")
    if not token:
        print(
            "Erreur : aucune variable DICORD_TOKEN trouvée.\n"
            "Copiez .env.example vers .env et remplissez votre token.\n"
            "Voir https://discord.com/developers/applications"
        )
        sys.exit(1)

    prefix = os.getenv("PREFIX", "!")
    bot = GamesBot(
        command_prefix=commands.when_mentioned_or(prefix),
        intents=discord.Intents.all(),
        help_command=commands.DefaultHelpCommand(no_category="Autres"),
    )

    bot.run(token)


if __name__ == "__main__":
    main()
