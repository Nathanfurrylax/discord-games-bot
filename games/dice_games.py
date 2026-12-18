"""Jeux de dés : yam's (yahtzee), 421, poker aux dés, etc."""

from __future__ import annotations

import random

import discord

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# YAM'S (YAHTZEE) — version simplifiée contre le bot
# ---------------------------------------------------------------------------

CATEGORIES = {
    "1": ("Un", lambda d: sum(x for x in d if x == 1)),
    "2": ("Deux", lambda d: sum(x for x in d if x == 2)),
    "3": ("Trois", lambda d: sum(x for x in d if x == 3)),
    "4": ("Quatre", lambda d: sum(x for x in d if x == 4)),
    "5": ("Cinq", lambda d: sum(x for x in d if x == 5)),
    "6": ("Six", lambda d: sum(x for x in d if x == 6)),
    "m": ("Minimale", lambda d: sum(sorted(d)[:3])),
    "M": ("Maximale", lambda d: sum(sorted(d)[-3:])),
    "p": ("Paire", lambda d: max((x for x in set(d) if d.count(x) >= 2), default=0) * 2),
    "f": ("Full", lambda d: 25 if len(set(d)) == 2 and d.count(d[0]) in (2, 3) else 0),
    "c": ("Carré", lambda d: 40 if any(d.count(x) >= 4 for x in set(d)) else 0),
    "y": ("Yam's", lambda d: 50 if len(set(d)) == 1 else 0),
}


def _dice_str(dice) -> str:
    return " ".join(f"`{d}`" for d in dice)


def _yam_best_category(dice, used) -> str:
    best, best_key = -1, None
    for key, (name, fn) in CATEGORIES.items():
        if key in used:
            continue
        score = fn(dice)
        if score > best:
            best, best_key = score, key
    return best_key


async def play_yam(ctx):
    used = set()
    p_score = 0
    b_score = 0
    await ctx.send(
        "🎲 **Yam's** (Yahtzee) — toi contre le bot !\n"
        "À chaque tour, tu lances 5 dés (deux relances possibles), puis tu choisis une catégorie.\n"
        "Catégories : `1`-`6` (sommes), `m` minimale, `M` maximale, `p` paire, "
        "`f` full (25), `c` carré (40), `y` yam's (50).\n"
        "Envoie `relance 1 3` pour relancer les dés 1 et 3, ou `garde` pour garder "
        "puis `categorie <lettre>` (ex : `categorie y`)."
    )

    for turn in range(9):
        dice = [random.randint(1, 6) for _ in range(5)]
        await ctx.send(
            f"▫️ Tour {turn + 1}/9 — **Tes dés** : {_dice_str(dice)}\n"
            "Envoie `relance ...` (numéros) ou `garde`."
        )
        # relances
        for roll in range(2):
            m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if m is None:
                return await ctx.send("⏱️ Temps écoulé.")
            content = m.content.strip().lower()
            if content.startswith("relance"):
                try:
                    idxs = [int(x) - 1 for x in content.split()[1:]]
                    for i in idxs:
                        if 0 <= i < 5:
                            dice[i] = random.randint(1, 6)
                except ValueError:
                    pass
                await ctx.send(f"🎲 Nouveaux dés : {_dice_str(dice)}")
            elif content == "garde" or content == "garde":
                break
            else:
                await ctx.send("Envoie `relance 1 2 ...` ou `garde`.")
        # choix catégorie
        await ctx.send(
            f"Choisis une catégorie pour {_dice_str(dice)} :\n"
            "Scores possibles → " + ", ".join(f"`{k}`={CATEGORIES[k][0]}" for k in CATEGORIES)
        )
        while True:
            m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if m is None:
                return await ctx.send("⏱️ Temps écoulé.")
            key = m.content.strip().lower().replace("categorie ", "")
            if key not in CATEGORIES or key in used:
                await ctx.send("❌ Catégorie invalide ou déjà utilisée.")
                continue
            break
        _, fn = CATEGORIES[key]
        score = fn(dice)
        used.add(key)
        p_score += score
        await ctx.send(f"✅ Catégorie **{CATEGORIES[key][0]}** : +{score} → total **{p_score}**")

        # tour du bot
        bdice = [random.randint(1, 6) for _ in range(5)]
        bk = _yam_best_category(bdice, used)
        if bk is None:
            b_score += 0
        else:
            b_score += CATEGORIES[bk][1](bdice)
            used.add(bk)
        await ctx.send(
            f"🤖 Mes dés : {_dice_str(bdice)} → "
            f"catégorie `{bk}` (+{CATEGORIES[bk][1](bdice) if bk else 0}) → total **{b_score}**"
        )

    if p_score > b_score:
        await ctx.send(f"🏆 **Tu gagnes {p_score} contre {b_score} !**")
    elif b_score > p_score:
        await ctx.send(f"🤖 Je gagne {b_score} contre {p_score} !")
    else:
        await ctx.send(f"🤝 Égalité à {p_score} !")


# ---------------------------------------------------------------------------
# 421
# ---------------------------------------------------------------------------

async def play_421(ctx):
    await ctx.send(
        "🎲 **421** — But : faire 4-2-1 (ou le meilleur point).\n"
        "Tu as 3 lancers. Envoie `lancer` pour lancer, puis un chiffre pour garder un dé "
        "(ex : `reposer 4`). Objectif : 421 > 111 > 611 > 511 > ..."
    )
    keep = []
    for attempt in range(3):
        if attempt == 0:
            await ctx.send("🔄 `lancer` pour lancer tes dés.")
            m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if m is None or "lancer" not in m.content.lower():
                return await ctx.send("⏱️ Abandon.")
        else:
            await ctx.send("Envoie `lancer` pour relancer les dés non gardés.")
            m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if m is None:
                return await ctx.send("⏱️ Temps écoulé.")
        dice = keep + [random.randint(1, 6) for _ in range(3 - len(keep))]
        await ctx.send(f"🎲 Tes dés : " + " ".join(f"`{d}`" for d in dice))
        if attempt < 2:
            await ctx.send("Pour garder un dé : `reposer 6` (par ex). Le bot continue seul pour le reste.")
            m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
            if m and m.content.startswith("reposer"):
                try:
                    v = int(m.content.split()[1])
                    keep = [v]
                except (ValueError, IndexError):
                    pass
    # score simple : 421 parfait
    if sorted(dice) == [1, 2, 4]:
        await ctx.send("🎉 **421 parfait !** Tu gagnes le point.")
    elif sum(dice) >= 12:
        await ctx.send("😎 Gros score, tu gagnes ce tour !")
    else:
        await ctx.send("😅 Score moyen. Le bot prend le point cette fois.")


# ---------------------------------------------------------------------------
# POKER AUX DÉS
# ---------------------------------------------------------------------------

def _poker_dice_score(dice) -> tuple:
    counts = sorted((dice.count(x) for x in set(dice)), reverse=True)
    if counts == [5]:
        return (6, "Yam's")
    if counts == [4, 1]:
        return (5, "Carré")
    if counts == [3, 2]:
        return (4, "Full")
    if counts == [3, 1, 1]:
        return (3, "Brelan")
    if counts[0] == 2 and len(counts) == 3:
        return (2, "Deux paires")
    if counts[0] == 2:
        return (1, "Paire")
    return (0, "Rien")


async def play_poker_des(ctx):
    await ctx.send(
        "🎰 **Poker aux dés**\nLance 5 dés et tente le meilleur tirage. "
        "Tu peux relancer une fois. Le bot fait pareil.\n"
        "Ordre : Rien < Paire < 2 paires < Brelan < Full < Carré < Yam's."
    )
    dice = [random.randint(1, 6) for _ in range(5)]
    await ctx.send("🎲 Tes dés : " + " ".join(f"`{d}`" for d in dice))
    await ctx.send("Envoie `relance` pour relancer, ou `garde` pour garder.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m and m.content.strip().lower() == "relance":
        keep = []
        idx_keep = []
        await ctx.send("Quels dés veux-tu garder ? Envoie `garde 1 3 5` (numéros) ou `garde` pour tout garder.")
        m2 = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
        if m2 and m2.content.startswith("garde"):
            for part in m2.content.split()[1:]:
                try:
                    i = int(part) - 1
                    if 0 <= i < 5:
                        idx_keep.append(i)
                except ValueError:
                    pass
        keep = [dice[i] for i in idx_keep]
        dice = keep + [random.randint(1, 6) for _ in range(5 - len(keep))]
        await ctx.send("🎲 Nouveaux dés : " + " ".join(f"`{d}`" for d in dice))
    ps = _poker_dice_score(dice)
    bdice = [random.randint(1, 6) for _ in range(5)]
    bs = _poker_dice_score(bdice)
    await ctx.send(
        f"🤖 Mes dés : " + " ".join(f"`{d}`" for d in bdice) + f" → **{bs[1]}**\n"
        f"Toi : **{ps[1]}**"
    )
    if ps[0] > bs[0]:
        await ctx.send("🏆 Tu gagnes !")
    elif bs[0] > ps[0]:
        await ctx.send("🤖 Je gagne !")
    else:
        await ctx.send("🤝 Égalité !")


# ---------------------------------------------------------------------------
# CRAPE / GRAND-PETIT
# ---------------------------------------------------------------------------

async def play_grand_petit(ctx):
    target = random.randint(1, 6)
    await ctx.send(
        f"🎲 **Grand-Petit**\nLe dé est lancé... c'est un **{target}**.\n"
        "Parier : `plus` (prochain dé > target), `moins` (<), `egal` (=)."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    bet = m.content.strip().lower()
    roll = random.randint(1, 6)
    await ctx.send(f"🎲 Le dé suivant : **{roll}**")
    if bet in ("plus", "moins", "egal"):
        if bet == "plus" and roll > target:
            await ctx.send("🏆 Gagné ! Le dé est plus grand.")
        elif bet == "moins" and roll < target:
            await ctx.send("🏆 Gagné ! Le dé est plus petit.")
        elif bet == "egal" and roll == target:
            await ctx.send("🏆 Gagné ! Égalité parfaite.")
        else:
            await ctx.send("❌ Perdu, le bot remporte la mise.")
    else:
        await ctx.send("❌ Choisis `plus`, `moins` ou `egal`.")


async def play_crape(ctx):
    await ctx.send(
        "🎲 **Crape** — jeu de dés d'ambiance.\n"
        "Chaque joueur lance 4 dés ; le meilleur score (représenté par la paire la plus "
        "haute, puis les dés restants) gagne. Le bot lance pour toi."
    )
    dice = sorted([random.randint(1, 6) for _ in range(4)], reverse=True)
    await ctx.send("🎲 Tes dés : " + " ".join(f"`{d}`" for d in dice))
    # meilleure paire
    best_pair = max((x for x in set(dice) if dice.count(x) >= 2), default=0)
    if best_pair:
        rest = sorted([d for d in dice if d != best_pair], reverse=True)
        await ctx.send(f"Paire de **{best_pair}**, restants {rest}.")
        score = best_pair * 100 + (rest[0] if rest else 0) * 10 + (rest[1] if len(rest) > 1 else 0)
    else:
        score = sum(dice)
        await ctx.send("Pas de paire, total simple.")
    bot_dice = sorted([random.randint(1, 6) for _ in range(4)], reverse=True)
    bpair = max((x for x in set(bot_dice) if bot_dice.count(x) >= 2), default=0)
    if bpair:
        brest = sorted([d for d in bot_dice if d != bpair], reverse=True)
        bscore = bpair * 100 + (brest[0] if brest else 0) * 10 + (brest[1] if len(brest) > 1 else 0)
    else:
        bscore = sum(bot_dice)
    await ctx.send(f"🤖 Mes dés : " + " ".join(f"`{d}`" for d in bot_dice) + f" (score {bscore})")
    if score > bscore:
        await ctx.send("🏆 Tu gagnes !")
    elif bscore > score:
        await ctx.send("🤖 Je gagne !")
    else:
        await ctx.send("🤝 Égalité !")


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------

_dice_games = [
    Game(
        name="yam",
        title="Yam's (Yahtzee)",
        category="Dés",
        description="Yam's contre le bot : 9 tours, catégories classiques.",
        play=play_yam,
        aliases=["yahtzee", "yams", "yam_"],
        duration="4-5 min",
    ),
    Game(
        name="421",
        title="421",
        category="Dés",
        description="Tentez le 4-2-1 en 3 lancers de dés.",
        play=play_421,
        aliases=["4_2_1"],
        duration="1-2 min",
    ),
    Game(
        name="poker_des",
        title="Poker aux dés",
        category="Dés",
        description="Lancez 5 dés, gardez les meilleurs, visez le yam's.",
        play=play_poker_des,
        aliases=["pokerdice", "poker_des"],
        duration="1-2 min",
    ),
    Game(
        name="grand_petit",
        title="Grand-Petit",
        category="Dés",
        description="Pariez si le prochain dé sera plus grand, plus petit ou égal.",
        play=play_grand_petit,
        aliases=["high_low", "grand_petit"],
        duration="30 s",
    ),
    Game(
        name="crape",
        title="Crape",
        category="Dés",
        description="Jeu de dés d'ambiance : meilleure paire en 4 dés gagne.",
        play=play_crape,
        aliases=["crapes"],
        duration="1 min",
    ),
]

for g in _dice_games:
    game_registry.register(g)
