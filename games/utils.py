"""Utilitaires partagés par les jeux."""

from __future__ import annotations

import asyncio
import random
from typing import Any, Awaitable, Callable, List, Optional

import discord

# ---------------------------------------------------------------------------
# Réponses / interactions
# ---------------------------------------------------------------------------

REACTIONS_YES_NO = ("✅", "❌")
REACTIONS_NUM = ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣")


async def wait_reaction(
    ctx,
    message: discord.Message,
    reactions: List[str],
    timeout: float = 30.0,
    allowed: Optional[List[int]] = None,
) -> Optional[str]:
    """Attend qu'un utilisateur clique sur une réaction. Retourne l'emoji."""

    for r in reactions:
        await message.add_reaction(r)

    def check(reaction, user):
        if user.bot:
            return False
        if allowed is not None and user.id not in allowed:
            return False
        return str(reaction.emoji) in reactions

    try:
        reaction, _ = await ctx.bot.wait_for(
            "reaction_add", timeout=timeout, check=check
        )
        return str(reaction.emoji)
    except asyncio.TimeoutError:
        return None


async def wait_text(
    ctx, timeout: float = 30.0, allowed: Optional[List[int]] = None
) -> Optional[discord.Message]:
    """Attend la réponse texte d'un joueur."""

    def check(m):
        if m.channel.id != ctx.channel.id:
            return False
        if m.author.bot:
            return False
        if allowed is not None and m.author.id not in allowed:
            return False
        return True

    try:
        return await ctx.bot.wait_for("message", timeout=timeout, check=check)
    except asyncio.TimeoutError:
        return None


async def ask_yes_no(ctx, question: str, timeout: float = 30.0) -> Optional[bool]:
    """Affiche une question ✅/❌. Retourne True/False/None (timeout)."""
    msg = await ctx.send(question)
    res = await wait_reaction(ctx, msg, list(REACTIONS_YES_NO), timeout)
    try:
        await msg.delete()
    except Exception:
        pass
    if res is None:
        return None
    return res == "✅"


def random_choice_weighted(pairs: List[tuple]) -> Any:
    """Choix pondéré pour une liste de (valeur, poids)."""
    total = sum(w for _, w in pairs)
    roll = random.uniform(0, total)
    upto = 0.0
    for val, w in pairs:
        upto += w
        if roll <= upto:
            return val
    return pairs[-1][0]


def fmt_list(items: List[str], join: str = ", ") -> str:
    return join.join(items)


def mention_multi(ids: List[int]) -> str:
    return " ".join(f"<@{i}>" for i in ids)
