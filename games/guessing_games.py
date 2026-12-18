"""Jeux de devinettes : mastermind, plus/moins, nombre mystère..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# MASTERMIND
# ---------------------------------------------------------------------------

COLORS = ["🔴", "🟡", "🔵", "🟢", "🟣", "🟠"]
COLOR_NAMES = ["rouge", "jaune", "bleu", "vert", "violet", "orange"]


async def play_mastermind(ctx):
    code = [random.choice(COLORS) for _ in range(4)]
    await ctx.send(
        "🧠 **Mastermind**\nJe cache une combinaison de 4 couleurs parmi : "
        f"{' '.join(COLORS)}\n"
        "Envoie `rouge jaune bleu vert` (une couleur par mot, ordre = indice).\n"
        "Réponse : ✅ = bonne couleur bien placée, ⚪ = bonne couleur mal placée."
    )
    for attempt in range(10):
        m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé. La combinaison était : " + " ".join(code))
        guess_tokens = []
        for word in m.content.lower().split():
            for i, name in enumerate(COLOR_NAMES):
                if name.startswith(word.strip()):
                    guess_tokens.append(COLORS[i])
                    break
        if len(guess_tokens) != 4:
            await ctx.send("❌ Envoie 4 couleurs (ex : `rouge jaune bleu vert`).")
            continue
        correct = sum(1 for a, b in zip(code, guess_tokens) if a == b)
        wrong_place = 0
        remaining_code = list(code)
        remaining_guess = list(guess_tokens)
        # enlève les bien placées
        for i in range(len(remaining_code) - 1, -1, -1):
            if remaining_code[i] == remaining_guess[i]:
                remaining_code.pop(i)
                remaining_guess.pop(i)
        for c in set(remaining_guess):
            wrong_place += min(remaining_code.count(c), remaining_guess.count(c))
        await ctx.send(
            f"{attempt + 1}/10 : {' '.join(guess_tokens)} → "
            f"{'✅' * correct}{'⚪' * wrong_place}"
        )
        if correct == 4:
            return await ctx.send("🎉 **Combinaison trouvée !** Tu es un génie.")
    await ctx.send("😵 Plus de tentatives. La combinaison était : " + " ".join(code))


# ---------------------------------------------------------------------------
# PLUS / MOINS
# ---------------------------------------------------------------------------

async def play_plus_moins(ctx):
    secret = random.randint(1, 100)
    await ctx.send(
        "🔢 **Plus / Moins**\nJ'ai choisi un nombre entre 1 et 100. "
        "Envoie ta proposition."
    )
    for attempt in range(10):
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            val = int(m.content)
        except ValueError:
            await ctx.send("❌ Envoie un nombre.")
            continue
        if val > secret:
            await ctx.send(f"⬇️ **{val}** est trop grand !")
        elif val < secret:
            await ctx.send(f"⬆️ **{val}** est trop petit !")
        else:
            return await ctx.send(
                f"🎉 **Bravo, c'était {secret}** en {attempt + 1} essai(s) !"
            )
    await ctx.send(f"😅 Tu n'as pas trouvé. C'était **{secret}**.")


# ---------------------------------------------------------------------------
# NOMBRE MYSTÈRE (avec chiffres, style "Bulls and Cows")
# ---------------------------------------------------------------------------

async def play_nombre_mystere(ctx):
    digits = random.sample("0123456789", 4)
    secret = "".join(digits)
    await ctx.send(
        "🕵️ **Nombre mystère**\nUn nombre de 4 chiffres distincts est caché.\n"
        "Bulls (B) = chiffre correct et bien placé, Cows (C) = chiffre correct mal placé.\n"
        "Envoie `1234` par exemple."
    )
    for attempt in range(10):
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé. Le nombre était : " + secret)
        guess = m.content.strip()
        if len(guess) != 4 or not guess.isdigit() or len(set(guess)) != 4:
            await ctx.send("❌ Envoie 4 chiffres distincts.")
            continue
        bulls = sum(1 for a, b in zip(secret, guess) if a == b)
        cows = sum(1 for d in guess if d in secret) - bulls
        await ctx.send(f"{attempt + 1}/10 : `{guess}` → **{bulls}B {cows}C**")
        if bulls == 4:
            return await ctx.send(f"🎉 **Trouvé : `{secret}`** en {attempt + 1} essais !")
    await ctx.send(f"😅 Perdu. Le nombre était `{secret}`.")


# ---------------------------------------------------------------------------
# LE JUSTE PRIX
# ---------------------------------------------------------------------------

async def play_juste_prix(ctx):
    price = random.randint(100, 1000)
    await ctx.send(
        "💰 **Le Juste Prix**\nUn article coûte entre 100 et 1000 €. "
        "Devine son prix exact ! Envoie un montant."
    )
    for attempt in range(7):
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            val = int(m.content)
        except ValueError:
            await ctx.send("❌ Envoie un montant en euros.")
            continue
        if val > price:
            await ctx.send(f"🔻 **{val} €**, c'est trop cher !")
        elif val < price:
            await ctx.send(f"🔺 **{val} €**, c'est pas assez !")
        else:
            return await ctx.send(
                f"🎉 **Exactement {price} € !** Tu gagnes l'article !"
            )
    await ctx.send(f"😅 Le juste prix était **{price} €**.")


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------

_guessing_games = [
    Game(
        name="mastermind",
        title="Mastermind",
        category="Devinettes",
        description="Retrouve une combinaison de 4 couleurs en 10 essais.",
        play=play_mastermind,
        aliases=["master_mind", "couleurs"],
        duration="3-5 min",
    ),
    Game(
        name="plus_moins",
        title="Plus / Moins",
        category="Devinettes",
        description="Devine le nombre secret entre 1 et 100.",
        play=play_plus_moins,
        aliases=["plusmoins", "higher_lower_num"],
        duration="1-2 min",
    ),
    Game(
        name="nombre_mystere",
        title="Nombre mystère",
        category="Devinettes",
        description="Devine un nombre de 4 chiffres distincts (Bulls & Cows).",
        play=play_nombre_mystere,
        aliases=["bulls_cows", "mystere"],
        duration="2-3 min",
    ),
    Game(
        name="juste_prix",
        title="Le Juste Prix",
        category="Devinettes",
        description="Devine le prix exact d'un article entre 100 et 1000€.",
        play=play_juste_prix,
        aliases=["justeprix", "just_price"],
        duration="1-2 min",
    ),
]

for g in _guessing_games:
    game_registry.register(g)
