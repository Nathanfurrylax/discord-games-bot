"""Client Discord du bot. Un cog central dispatche tous les jeux."""

from __future__ import annotations

from typing import Dict, List, Optional

import discord
from discord import app_commands
from discord.ext import commands

from games import game_registry
from games.base import Game
from games import utils


class GamesBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._game_cache: dict = {}
        # Mapping nom_commande -> ID de commande (pour les références cliquables)
        self._slash_ids: Dict[str, str] = {}

    async def setup_hook(self) -> None:
        await self.add_cog(GamesCog(self))
        # Synchronisation des commandes slash (si GUILD_ID défini en .env)
        await self.tree.sync()
        # Récupérer les IDs pour rendre les commandes cliquables
        await self._refresh_slash_ids()

    async def _refresh_slash_ids(self) -> None:
        """Charge les IDs des commandes slash pour les mentions cliquables (</cmd:id>)."""
        try:
            cmds = await self.tree.fetch_commands()
            self._slash_ids = {cmd.name: str(cmd.id) for cmd in cmds}
        except Exception:
            # Si la récupération échoue, on garde un mapping vide ;
            # le fallback affichera ` /commande` en texte simple.
            self._slash_ids = {}

    def slash_mention(self, name: str, sub: Optional[str] = None) -> str:
        """Renvoie une commande slash cliquable (bleue) si son ID est connu.

        Exemple : `</play:123456789>` -> affichée en bleu, cliquable.
        Si l'ID n'est pas encore connu, renvoie ` /play` en texte simple.
        """
        cid = self._slash_ids.get(name)
        if cid:
            return f"</{name}{(' ' + sub) if sub else ''}:{cid}>"
        return f"/{name}{(' ' + sub) if sub else ''}"


class GamesCog(commands.Cog, description="🎮 100+ jeux"):
    def __init__(self, bot: GamesBot):
        self.bot = bot
        self._register_slash()

    # ------------------------------------------------------------------
    # Commandes prefix (texte)
    # ------------------------------------------------------------------

    @commands.command(name="games", aliases=["jeux", "listegames"])
    async def games_list(self, ctx):
        """Liste tous les jeux disponibles."""
        games = game_registry.all
        if not games:
            return await ctx.send("Aucun jeu enregistré.")
        by_cat = {}
        for g in games:
            by_cat.setdefault(g.category, []).append(g)

        embed = discord.Embed(
            title="🎮 Catalogue de jeux",
            description=(
                f"**{len(games)} jeux disponibles.**\n"
                "Jouez avec `!play <jeu>` ou `/play`. Utilisez `!play help` pour l'aide."
            ),
            color=discord.Color.blurple(),
        )
        for cat, items in sorted(by_cat.items()):
            names = ", ".join(f"`{g.name}`" for g in items)
            embed.add_field(name=f"{cat} ({len(items)})", value=names, inline=False)
        embed.set_footer(text="Astuce : essayez /play tictactoe ou /play mastermind")
        await ctx.send(embed=embed)

    @commands.command(name="play", aliases=["jouer", "game"])
    async def play(self, ctx, *, game_name: str = ""):
        """Joue à un jeu. Ex : !play tictactoe / !play mastermind."""
        game_name = game_name.strip()
        if not game_name:
            return await ctx.send(
                "Indique un jeu : `!play <nom>`. Voir `!games` pour la liste."
            )
        if game_name.lower() in ("help", "aide", "?"):
            return await self._play_help(ctx)

        game = game_registry.get(game_name)
        if game is None:
            return await ctx.send(
                f"❌ Jeu `{game_name}` introuvable.\n"
                "Utilise `!games` pour voir le catalogue, ou `!play help`."
            )
        await self._run(ctx, game)

    async def _play_help(self, ctx):
        embed = discord.Embed(
            title="Comment jouer ?",
            description=(
                "• `!games` — catalogue complet des jeux\n"
                "• `!play <jeu>` — lance un jeu (ex : `!play pendu`)\n"
                "• `/play <jeu>` — idem en commande slash\n"
                "• Beaucoup de jeux se jouent seul contre le bot, d'autres à plusieurs."
            ),
            color=discord.Color.green(),
        )
        # Exemples de jeux populaires
        samples = ["tictactoe", "mastermind", "yam", "pendu", "blackjack", "quiz"]
        embed.add_field(
            name="Populaires",
            value=", ".join(f"`{s}`" for s in samples),
            inline=False,
        )
        await ctx.send(embed=embed)

    # ------------------------------------------------------------------
    # Commandes slash
    # ------------------------------------------------------------------

    def _register_slash(self):
        @app_commands.command(name="play", description="Joue à un mini-jeu du bot")
        @app_commands.describe(game="Nom du jeu (ex : tictactoe, mastermind...)")
        async def slash_play(interaction: discord.Interaction, game: str):
            await self._slash_run(interaction, game)

        @app_commands.command(name="games", description="Liste tous les jeux disponibles")
        async def slash_games(interaction: discord.Interaction):
            game = game_registry.all
            by_cat = {}
            for g in game:
                by_cat.setdefault(g.category, []).append(g)
            embed = discord.Embed(
                title="🎮 Catalogue de jeux",
                description=f"**{len(game)} jeux disponibles.**",
                color=discord.Color.blurple(),
            )
            for cat, items in sorted(by_cat.items()):
                names = ", ".join(f"`{g.name}`" for g in items)
                embed.add_field(name=f"{cat} ({len(items)})", value=names, inline=False)
            await interaction.response.send_message(embed=embed)

        @app_commands.command(
            name="help",
            description="Affiche l'aide du bot avec les commandes cliquables",
        )
        async def slash_help(interaction: discord.Interaction):
            await self._slash_help(interaction)

        self.bot.tree.add_command(slash_play)
        self.bot.tree.add_command(slash_games)
        self.bot.tree.add_command(slash_help)

    async def _slash_help(self, interaction: discord.Interaction):
        """Embed d'aide avec commandes slash cliquables (bleues)."""
        # Références cliquables (rendues bleues par Discord)
        ref_play = self.bot.slash_mention("play", "<jeu>")
        ref_games = self.bot.slash_mention("games")
        ref_help = self.bot.slash_mention("help")

        embed = discord.Embed(
            title="🎮 Aide — Discord Games Bot",
            description=(
                f"Bienvenue ! Voici les commandes principales. "
                "**Cliquez sur une commande en bleu** pour l'insérer dans le chat, "
                "puis validez avec Entrée."
            ),
            color=discord.Color.blurple(),
        )

        embed.add_field(
            name="📖 Commandes principales",
            value=(
                f"• {ref_games} — liste tous les jeux disponibles\n"
                f"• {ref_play} — lance un jeu (ex : `{ref_play}`)\n"
                f"• {ref_help} — réaffiche cette aide"
            ),
            inline=False,
        )

        embed.add_field(
            name="🎯 Exemples de jeux populaires",
            value=(
                f"• {ref_play} avec `tictactoe` (morpion)\n"
                f"• {ref_play} avec `mastermind`\n"
                f"• {ref_play} avec `yam` (Yams / Yahtzee)\n"
                f"• {ref_play} avec `pendu`\n"
                f"• {ref_play} avec `blackjack`\n"
                f"• {ref_play} avec `quiz_france`"
            ),
            inline=False,
        )

        # Catégories disponibles
        by_cat: Dict[str, List[Game]] = {}
        for g in game_registry.all:
            by_cat.setdefault(g.category, []).append(g)
        cats = ", ".join(f"{cat} ({len(items)})" for cat, items in sorted(by_cat.items()))
        embed.add_field(
            name="🗂️ Catégories",
            value=f"{cats}\n\nAstuce : utilisez {ref_games} pour voir tous les jeux.",
            inline=False,
        )

        embed.set_footer(
            text=f"{len(game_registry)} jeux • commandes slash cliquables"
        )
        await interaction.response.send_message(embed=embed)

    async def _slash_run(self, interaction, game_name: str):
        game = game_registry.get(game_name)
        if game is None:
            await interaction.response.send_message(
                f"❌ Jeu `{game_name}` introuvable. Voir /games."
            )
            return
        ctx = await self.bot.get_context(interaction)
        # Pour les commandes slash, on doit répondre une première fois
        try:
            await interaction.response.defer()
        except Exception:
            pass
        await self._run(ctx, game)

    # ------------------------------------------------------------------
    # Exécution
    # ------------------------------------------------------------------

    async def _run(self, ctx, game: Game):
        # Vérification du nombre de joueurs (si requis)
        if game.requires_min_players and game.min_players > 1:
            await ctx.send(
                f"🎮 **{game.title}** nécessite {game.min_players} joueurs.\n"
                "Ce jeu n'est pas encore lancé en salle multijoueur automatique : "
                "rassemblez vos amis et lancez la partie manuellement."
            )
            return
        try:
            await game.play(ctx)
        except Exception as exc:  # pragma: no cover
            import traceback

            traceback.print_exc()
            try:
                await ctx.send(f"❌ Une erreur est survenue pendant le jeu : `{exc}`")
            except Exception:
                pass


async def setup(bot):
    await bot.add_cog(GamesCog(bot))
