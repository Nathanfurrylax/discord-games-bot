"""Jeux classiques supplémentaires : dés, cartes, mots, logique..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# DÉ : 421, somme, bracelet, yatzee mini, poker as
# ---------------------------------------------------------------------------

async def play_oc_oeil(ctx):
    # Jeu de l'œil : deviner la somme de deux dés
    d1, d2 = random.randint(1, 6), random.randint(1, 6)
    await ctx.send(f"👁️ **L'Œil**\nDeux dés ont été lancés en secret. La somme est entre 2 et 12.\nEnvoie ta prédiction de somme.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. Les dés donnaient {d1}+{d2}={d1+d2}.")
    try:
        guess = int(m.content)
    except ValueError:
        return await ctx.send("❌ Envoie un nombre.")
    if guess == d1 + d2:
        await ctx.send(f"🎉 Exact ! {d1}+{d2}={d1+d2}, œil de lynx !")
    else:
        delta = abs(guess - (d1 + d2))
        msg = f"😅 C'était {d1}+{d2}={d1+d2}."
        if delta == 1:
            msg += " (si proche !)"
        await ctx.send(msg)


async def play_double_des(ctx):
    await ctx.send("🎲 **Double dé**\nLance les dés et tente un double !")
    d1, d2 = random.randint(1, 6), random.randint(1, 6)
    await ctx.send(f"🎲 {d1} et {d2}")
    if d1 == d2:
        await ctx.send("🎉 **Double !** Tu gagnes le point.")
    else:
        await ctx.send("Pas de double cette fois. Total : " + str(d1 + d2) + ".")


async def play_yathzee_mini(ctx):
    # 3 lancers, on garde, on cherche le meilleur score possible
    await ctx.send("🎲 **Yahtzee mini**\n3 lancers de 5 dés. Garde les bons, relance les autres.\nEnvoie `garde 1 2 3` pour garder des dés (numéros), ou `relance`.")
    dice = [random.randint(1, 6) for _ in range(5)]
    keep = []
    await ctx.send("🎲 Départ : " + " ".join(f"`{d}`" for d in dice))
    for turn in range(2):
        m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
        if m is None:
            break
        if m.content.strip().lower().startswith("garde"):
            try:
                idx = [int(x) - 1 for x in m.content.split()[1:]]
                keep = [dice[i] for i in idx if 0 <= i < 5]
            except ValueError:
                pass
        dice = keep + [random.randint(1, 6) for _ in range(5 - len(keep))]
        await ctx.send("🎲 " + " ".join(f"`{d}`" for d in dice))
    counts = sorted((dice.count(x) for x in set(dice)), reverse=True)
    if counts and counts[0] == 5:
        result = "Yam's ! 🏆"
    elif counts and counts[0] == 4:
        result = "Carré ! 🎉"
    elif counts and counts[0] == 3 and len(counts) > 1 and counts[1] == 2:
        result = "Full ! 😎"
    elif counts and counts[0] >= 3:
        result = "Brelan ! 👍"
    elif counts and counts[0] == 2:
        result = "Une paire."
    else:
        result = "Rien de spécial."
    await ctx.send("Résultat : " + result)


async def play_menteur_des(ctx):
    await ctx.send("🃏 **Menteur**\nJe jette 5 dés et je te dis un résultat. Crois-moi ou conteste-moi !\nEnvoie `croire` ou `contester`.")
    # le bot ment dans 40% des cas
    dice = [random.randint(1, 6) for _ in range(5)]
    real = sorted(dice, reverse=True)
    lies = False
    if random.random() < 0.4:
        lies = True
        claim = [random.randint(1, 6) for _ in range(5)]
    else:
        claim = real
    await ctx.send("🎲 Mes dés : " + " ".join(f"`{d}`" for d in claim))
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip().lower().startswith("contester"):
        if lies:
            await ctx.send(f"😳 Pris en flagrant délit ! Mes vrais dés étaient : {' '.join(f'`{d}`' for d in real)}. Tu gagnes.")
        else:
            await ctx.send("😇 J'étais honnête ! Tu as contesté à tort, je gagne.")
    else:
        if lies:
            await ctx.send(f"🤑 Tu m'as cru... mais je mentais ! Mes vrais dés : {' '.join(f'`{d}`' for d in real)}. Je gagne.")
        else:
            await ctx.send("🤝 Tu as bien fait de me croire, j'étais honnête. Égalité.")


# ---------------------------------------------------------------------------
# CARTES : 31, bataille simplifiée, preserv, sirocco simple
# ---------------------------------------------------------------------------

RANKS = {"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"10":10,"V":11,"D":12,"R":13,"As":14}


async def play_trente_et_un(ctx):
    # simplifié : on tire 3 cartes, on vise près de 31
    cards = [random.choice(list(RANKS.keys())) for _ in range(3)]
    total = sum(RANKS[c] for c in cards)
    await ctx.send(f"🃏 **31**\nTes cartes : {' '.join(f'`{c}`' for c in cards)} = **{total}**\nBut : approcher de 31. Envoie `ajouter` pour prendre une carte, `rester`.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is not None and m.content.strip().lower() == "ajouter":
        nc = random.choice(list(RANKS.keys()))
        cards.pop(0)
        cards.append(nc)
        total = sum(RANKS[c] for c in cards)
        await ctx.send(f"Nouvelle carte : `{nc}` → {' '.join(f'`{c}`' for c in cards)} = **{total}**")
    bot_total = sum(RANKS[random.choice(list(RANKS.keys()))] for _ in range(3))
    await ctx.send(f"🤖 Le bot a **{bot_total}**.")
    bonus = 0
    if total == 31:
        bonus = 5
    elif total > 26:
        bonus = 3
    elif total > 21:
        bonus = 1
    bbonus = 0
    if bot_total == 31:
        bbonus = 5
    elif bot_total > 26:
        bbonus = 3
    elif bot_total > 21:
        bbonus = 1
    if total + bonus > bot_total + bbonus:
        await ctx.send("🏆 Tu gagnes ce tour !")
    elif bot_total + bbonus > total + bonus:
        await ctx.send("🤖 Le bot gagne.")
    else:
        await ctx.send("🤝 Égalité.")


async def play_haute_carte(ctx):
    await ctx.send("🃏 **Haute carte**\nChacun tire une carte, la plus haute gagne. Envoie `tirer`.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    p = random.choice(list(RANKS.keys()))
    b = random.choice(list(RANKS.keys()))
    await ctx.send(f"Toi : `{p}` | Bot : `{b}`")
    if RANKS[p] > RANKS[b]:
        await ctx.send("🏆 Tu gagnes !")
    elif RANKS[b] > RANKS[p]:
        await ctx.send("🤖 Je gagne.")
    else:
        await ctx.send("🤝 Égalité.")


async def play_carte_cachee(ctx):
    # devine si la carte suivante est plus haute ou plus basse
    current = random.choice(list(RANKS.keys()))
    await ctx.send(f"🎴 **Carte cachée**\nMa carte actuelle est `{current}`. Penses-tu que la suivante sera plus `haute` ou plus `basse` ?")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    bet = m.content.strip().lower()
    nxt = random.choice(list(RANKS.keys()))
    await ctx.send(f"La carte suivante est `{nxt}`.")
    if bet.startswith("hau") and RANKS[nxt] > RANKS[current]:
        await ctx.send("🎉 Bonne prédiction !")
    elif bet.startswith("bas") and RANKS[nxt] < RANKS[current]:
        await ctx.send("🎉 Bonne prédiction !")
    else:
        await ctx.send("😅 Dommage, le bot gagne.")


# ---------------------------------------------------------------------------
# LOGIQUE / MATHÉMATIQUE AVANCÉE
# ---------------------------------------------------------------------------

async def play_somme_hypothese(ctx):
    # devine la moyenne d'une suite
    seq = [random.randint(10, 99) for _ in range(5)]
    avg = sum(seq) // len(seq)
    await ctx.send(f"🔢 **Moyenne**\nTrouve la moyenne entière de : {', '.join(map(str, seq))}\nEnvoie ta réponse.")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La moyenne était {avg}.")
    try:
        if int(m.content) == avg:
            await ctx.send("🎉 Parfait !")
        else:
            await ctx.send(f"😅 La moyenne était {avg}.")
    except ValueError:
        await ctx.send("❌ Envoie un nombre.")


async def play_multiple_context(ctx):
    num = random.randint(2, 30)
    k = random.randint(2, 12)
    await ctx.send(f"✖️ **Multiple**\nTrouve un multiple de **{k}** entre 1 et 100.\nEnvoie un nombre.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    try:
        val = int(m.content)
        if val % k == 0 and 1 <= val <= 100:
            await ctx.send(f"✅ {val} est bien un multiple de {k}.")
        else:
            await ctx.send(f"❌ {val} n'est pas un multiple de {k}.")
    except ValueError:
        await ctx.send("❌ Envoie un nombre.")


async def play_theorie_probabilite(ctx):
    # Une question de probabilité simple
    await ctx.send("🎲 **Probabilité**\nQuelle est la probabilité d'obtenir un 6 avec un dé équitable ? Réponds en fraction (ex : `1/6`).")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip() in ("1/6", "1 sur 6", "1/6 ~ 16.7%"):
        await ctx.send("🎉 Exact ! 1/6.")
    else:
        await ctx.send("La réponse était 1/6.")


# ---------------------------------------------------------------------------
# GÉOGRAPHIE / CULTURE EXPRESS
# ---------------------------------------------------------------------------

CAPITALS = [
    ("France","Paris"), ("Espagne","Madrid"), ("Italie","Rome"), ("Allemagne","Berlin"),
    ("Angleterre","Londres"), ("Portugal","Lisbonne"), ("Belgique","Bruxelles"),
    ("Suisse","Berne"), ("Grèce","Athènes"), ("Japon","Tokyo"), ("Canada","Ottawa"),
    ("Brésil","Brasilia"), ("Argentine","Buenos Aires"), ("Australie","Canberra"),
]


async def play_capitale(ctx):
    country, capital = random.choice(CAPITALS)
    await ctx.send(f"🌍 **Capitale**\nQuelle est la capitale de **{country}** ?")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. C'était {capital}.")
    if m.content.strip().lower() == capital.lower():
        await ctx.send(f"🎉 Exact : {capital} !")
    else:
        await ctx.send(f"😅 C'était {capital}.")


DONNEES_CULTURE = [
    ("Combien de côtés a un triangle ?","3"),
    ("Quelle est la couleur du ciel par beau temps ?","bleu"),
    ("Combien y a-t-il de jours dans une année bissextile ?","366"),
    ("Combien de minutes dans une heure ?","60"),
    ("Quel est le plus grand mammifère ?","baleine"),
    ("Combien y a-t-il de saisons ?","4"),
    ("Quelle est la planète la plus proche du soleil ?","mercure"),
    ("Combien de doigts a un être humain (aux deux mains) ?","10"),
    ("Quel est le contraire de 'grand' ?","petit"),
    ("Combien de roues a une voiture classique ?","4"),
]


async def play_culture_express(ctx):
    q, a = random.choice(DONNEES_CULTURE)
    await ctx.send(f"🧠 **Culture express**\n{q}\nEnvoie ta réponse.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. Réponse : {a}.")
    if m.content.strip().lower() == a.lower():
        await ctx.send("🎉 Bonne réponse !")
    else:
        await ctx.send(f"😅 La réponse était : {a}.")


async def _play_devine_pays_par_flag(ctx):
    # Drapeaux par emoji
    flags = {"🇫🇷": "France", "🇪🇸": "Espagne", "🇮🇹": "Italie", "🇩🇪": "Allemagne",
             "🇬🇧": "Royaume-Uni", "🇵🇹": "Portugal", "🇧🇪": "Belgique",
             "🇨🇭": "Suisse", "🇬🇷": "Grèce", "🇯🇵": "Japon", "🇨🇦": "Canada",
             "🇧🇷": "Brésil", "🇦🇷": "Argentine", "🇦🇺": "Australie"}
    flag, country = random.choice(list(flags.items()))
    await ctx.send(f"🚩 **Drapeau**\nÀ quel pays appartient ce drapeau ? {flag}")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. C'était {country}.")
    if m.content.strip().lower() == country.lower():
        await ctx.send(f"🎉 Exact : {country} !")
    else:
        await ctx.send(f"😅 C'était {country}.")


_classic_games = [
    Game(name="oc_oeil", title="L'Œil", category="Dés",
         description="Devine la somme de deux dés lancés en secret.",
         play=play_oc_oeil, aliases=["oeil", "devinette_des"], duration="30 s"),
    Game(name="double_des", title="Double dé", category="Dés",
         description="Lance deux dés et tente d'obtenir un double.",
         play=play_double_des, aliases=["doubledes"], duration="15 s"),
    Game(name="yahtzee_mini", title="Yahtzee mini", category="Dés",
         description="3 lancers de 5 dés pour viser le meilleur score.",
         play=play_yathzee_mini, aliases=["yatzee_mini"], duration="1 min"),
    Game(name="menteur_des", title="Menteur aux dés", category="Dés",
         description="Crois-tu le résultat annoncé par le bot ?",
         play=play_menteur_des, aliases=["menteur"], duration="1 min"),
    Game(name="trente_et_un", title="31", category="Cartes",
         description="Approche de 31 avec 3 cartes.",
         play=play_trente_et_un, aliases=["trente", "31"], duration="1 min"),
    Game(name="haute_carte", title="Haute carte", category="Cartes",
         description="Chacun tire une carte, la plus haute gagne.",
         play=play_haute_carte, aliases=["cartel_plus_haute"], duration="30 s"),
    Game(name="carte_cachee", title="Carte cachée", category="Cartes",
         description="Devine si la prochaine carte sera plus haute ou plus basse.",
         play=play_carte_cachee, aliases=["cachee"], duration="30 s"),
    Game(name="somme_hypothese", title="Moyenne", category="Maths",
         description="Trouve la moyenne d'une suite de nombres.",
         play=play_somme_hypothese, aliases=["moyenne"], duration="1 min"),
    Game(name="multiple", title="Multiple", category="Maths",
         description="Trouve un multiple d'un nombre donné.",
         play=play_multiple_context, aliases=["multiples"], duration="30 s"),
    Game(name="probabilite", title="Probabilité", category="Maths",
         description="Réponds à une question de probabilité simple.",
         play=play_theorie_probabilite, aliases=["probabilites"], duration="30 s"),
    Game(name="capitale", title="Capitale", category="Quiz",
         description="Trouve la capitale d'un pays.",
         play=play_capitale, aliases=["capitales"], duration="30 s"),
    Game(name="culture_express", title="Culture express", category="Quiz",
         description="Question de culture générale rapide.",
         play=play_culture_express, aliases=["culture"], duration="30 s"),
    Game(name="drapeau", title="Drapeau", category="Quiz",
         description="Reconnais le pays d'après son drapeau.",
         play=_play_devine_pays_par_flag, aliases=["flags"], duration="30 s"),
]

for g in _classic_games:
    game_registry.register(g)
