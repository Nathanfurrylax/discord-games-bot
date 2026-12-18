"""Jeux de cartes : blackjack, bataille des cartes, sirocco..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

CARD_VALUES = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "V", "D", "R", "As"]
CARD_SUITS = ["♠", "♥", "♦", "♣"]


def draw_card() -> tuple:
    return random.choice(CARD_VALUES), random.choice(CARD_SUITS)


def card_str(card) -> str:
    return f"`{card[0]}{card[1]}`"


def hand_value(hand) -> int:
    total = 0
    aces = 0
    for v, _ in hand:
        if v in "23456789":
            total += int(v)
        elif v == "10":
            total += 10
        elif v in "VDR":
            total += 10
        else:  # As
            aces += 1
            total += 11
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


async def play_blackjack(ctx):
    await ctx.send(
        "🃏 **Blackjack**\nBut : approcher de 21 sans dépasser. "
        "Envoie `carte` pour tirer, `rester` pour t'arrêter."
    )
    player = [draw_card(), draw_card()]
    dealer = [draw_card()]
    await ctx.send(
        f"Toi : {' '.join(card_str(c) for c in player)} = **{hand_value(player)}**\n"
        f"Croupier : {card_str(dealer[0])} + ?"
    )
    while True:
        if hand_value(player) > 21:
            return await ctx.send("💥 **Dépassé !** Tu perds.")
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        if m.content.lower() in ("carte", "tirer", "hit"):
            player.append(draw_card())
            await ctx.send(
                f"Toi : {' '.join(card_str(c) for c in player)} = **{hand_value(player)}**"
            )
        elif m.content.lower() in ("rester", "stay", "stop"):
            break
        else:
            await ctx.send("Envoie `carte` ou `rester`.")
    while hand_value(dealer) < 17:
        dealer.append(draw_card())
    await ctx.send(
        f"Croupier : {' '.join(card_str(c) for c in dealer)} = **{hand_value(dealer)}**"
    )
    p, d = hand_value(player), hand_value(dealer)
    if d > 21 or p > d:
        await ctx.send("🏆 Tu gagnes !")
    elif p < d:
        await ctx.send("🤖 Le croupier gagne.")
    else:
        await ctx.send("🤝 Égalité (push).")


async def play_bataille_cartes(ctx):
    await ctx.send(
        "🃏 **Bataille des cartes**\nChaque manche, on tire une carte. La plus forte gagne. "
        "Rang : 2 < 3 < ... < 10 < V < D < R < As. Envoie `tirer` pour jouer."
    )
    rank = {v: i for i, v in enumerate(CARD_VALUES)}
    p_wins = 0
    b_wins = 0
    for _ in range(5):
        m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        if m.content.strip().lower() != "tirer":
            await ctx.send("Envoie `tirer` pour jouer une manche.")
            continue
        p, b = draw_card(), draw_card()
        await ctx.send(f"Toi : {card_str(p)} | Bot : {card_str(b)}")
        if rank[p[0]] > rank[b[0]]:
            p_wins += 1
            await ctx.send("➡️ Point pour toi !")
        elif rank[b[0]] > rank[p[0]]:
            b_wins += 1
            await ctx.send("➡️ Point pour moi !")
        else:
            await ctx.send("➡️ Égalité, personne ne marque.")
    await ctx.send(f"Final : **Toi {p_wins}** — **Bot {b_wins}**")
    if p_wins > b_wins:
        await ctx.send("🏆 Tu gagnes la bataille !")
    elif b_wins > p_wins:
        await ctx.send("🤖 Je gagne la bataille !")
    else:
        await ctx.send("🤝 Égalité générale !")


# ---------------------------------------------------------------------------
# SIROCCO (version simplifiée)
# ---------------------------------------------------------------------------

async def play_sirocco(ctx):
    await ctx.send(
        "🌪️ **Sirocco** (simplifié)\nUn jeu de cartes d'ambiance où chaque joueur pose "
        "une carte de valeur supérieure. Le bot joue contre toi.\n"
        "Envoie `joue` quand tu veux jouer ta carte."
    )
    # piles simplifiées
    my_hand = [draw_card() for _ in range(5)]
    bot_hand = [draw_card() for _ in range(5)]
    middle = []
    await ctx.send(f"Ta main : {' '.join(card_str(c) for c in my_hand)}")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None or m.content.strip().lower() != "joue":
        return await ctx.send("⏱️ Abandon.")
    # joue la carte la plus haute
    rank = {v: i for i, v in enumerate(CARD_VALUES)}
    my_hand.sort(key=lambda c: rank[c[0]])
    played = my_hand.pop()
    middle.append(played)
    await ctx.send(f"Tu poses {card_str(played)}.")
    bot_play = max(bot_hand, key=lambda c: rank[c[0]])
    bot_hand.remove(bot_play)
    middle.append(bot_play)
    await ctx.send(f"Je pose {card_str(bot_play)}.")
    if rank[played[0]] > rank[bot_play[0]]:
        await ctx.send("🏆 Ta carte est la plus forte : tu prends le point !")
    elif rank[bot_play[0]] > rank[played[0]]:
        await ctx.send("🤖 Ma carte est plus forte : point pour moi.")
    else:
        await ctx.send("🤝 Égalité, la pile est partagée.")


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------

_card_games = [
    Game(
        name="blackjack",
        title="Blackjack",
        category="Cartes",
        description="Approche de 21 sans dépasser contre le croupier.",
        play=play_blackjack,
        aliases=["21", "bj", "black_jack"],
        duration="2-3 min",
    ),
    Game(
        name="bataille_cartes",
        title="Bataille des cartes",
        category="Cartes",
        description="5 manches, la carte la plus forte gagne le point.",
        play=play_bataille_cartes,
        aliases=["bataille_carte", "war"],
        duration="1 min",
    ),
    Game(
        name="sirocco",
        title="Sirocco",
        category="Cartes",
        description="Jeu de cartes d'ambiance contre le bot.",
        play=play_sirocco,
        aliases=["siroco"],
        duration="1 min",
    ),
]

for g in _card_games:
    game_registry.register(g)
