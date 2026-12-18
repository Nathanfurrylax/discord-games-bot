"""Dernière vague de jeux variés pour compléter le catalogue >100."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# MÉMOIRE / PUZZLES LOGIQUES
# ---------------------------------------------------------------------------

async def play_memoire_pair(ctx):
    emojis = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍐", "🍒", "🍉"]
    chosen = random.sample(emojis, 4) * 2
    random.shuffle(chosen)
    await ctx.send(
        "🧩 **Mémoire**\n16 cartes (8 paires) sont mélangées. "
        "Rappelle-toi des positions. Envoie `retourner 1 5` pour révéler deux positions (1-16)."
    )
    revealed = [False] * 16
    found = set()
    attempts = 0
    while len(found) < 8:
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            parts = m.content.replace("retourner", "").split()
            a, b = int(parts[0]) - 1, int(parts[1]) - 1
        except (ValueError, IndexError):
            await ctx.send("❌ Format : `retourner 1 5`.")
            continue
        if not (0 <= a < 16 and 0 <= b < 16) or a == b:
            await ctx.send("❌ Indices invalides (1-16, différents).")
            continue
        attempts += 1
        if chosen[a] == chosen[b] and a not in found and b not in found:
            found.add(a); found.add(b)
            await ctx.send(f"✅ Paire trouvée : {chosen[a]} en {a+1} et {b+1} ! ({len(found)}/8)")
        else:
            await ctx.send(f"❌ {chosen[a]} (pos {a+1}) et {chosen[b]} (pos {b+1}) — pas une paire.")
    await ctx.send(f"🏆 **Jeu terminé en {attempts} essais !** Belle mémoire.")


async def play_est_premier(ctx):
    num = random.choice([7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 49, 51, 57, 63, 77, 91])
    await ctx.send(f"🔢 **Nombre premier ?**\n{num} est-il un nombre premier ? (oui/non)")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    is_prime = num > 1 and all(num % i for i in range(2, int(num**0.5) + 1))
    val = m.content.strip().lower() in ("oui", "o", "yes", "1", "true", "vrai")
    if val == is_prime:
        await ctx.send(f"✅ Bonne réponse ! {num} est {'premier' if is_prime else 'composé'}.")
    else:
        await ctx.send(f"❌ {num} est {'premier' if is_prime else 'composé'}.")


async def play_triangle_arithmetique(ctx):
    # Trouver le nombre suivant dans une suite simple
    seq_type = random.choice(["add", "mul", "sqrt"])
    if seq_type == "add":
        a, r = random.randint(1, 5), random.randint(2, 6)
        seq = [a + i * r for i in range(4)]
        nxt = a + 4 * r
    elif seq_type == "mul":
        a, r = random.randint(1, 3), random.randint(2, 4)
        seq = [a * (r ** i) for i in range(4)]
        nxt = a * (r ** 4)
    else:
        base = random.randint(2, 9)
        seq = [base ** 2, base, 1, 0]
        nxt = None  # palindrome case
    if nxt is None:
        await ctx.send("🎲 Suite : " + ", ".join(map(str, seq)) + " — que vient-il ensuite ?")
        return await ctx.send("Réponse : 0 puis 1, 4, 9... (les carrés descendent puis remontent).")
    await ctx.send(
        f"🔢 **Suite de nombres**\nTrouve le nombre suivant : "
        f"{', '.join(map(str, seq))}, ?"
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La réponse était {nxt}.")
    try:
        if int(m.content) == nxt:
            await ctx.send("🎉 Parfait !")
        else:
            await ctx.send(f"😅 La réponse était {nxt}.")
    except ValueError:
        await ctx.send("❌ Envoie un nombre.")


# ---------------------------------------------------------------------------
# JEUX DE RÔLE / SIMULATION RAPIDE
# ---------------------------------------------------------------------------

async def play_caillou_papier_ciseaux_v2(ctx):
    await ctx.send("🪨📄✂️ **Chifoumi best of 3**\nEnvoie `pierre`, `feuille` ou `ciseaux`.")
    beats = {"pierre": "ciseaux", "feuille": "pierre", "ciseaux": "feuille"}
    wins = 0
    for i in range(3):
        m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        choice = m.content.strip().lower()
        if choice not in beats:
            await ctx.send("❌ Choisis `pierre`, `feuille` ou `ciseaux`.")
            continue
        bot = random.choice(list(beats.keys()))
        await ctx.send(f"Toi : {choice} | Moi : {bot}")
        if choice == bot:
            await ctx.send("Égalité")
        elif beats[choice] == bot:
            wins += 1
            await ctx.send("Point pour toi !")
        else:
            await ctx.send("Point pour moi !")
        if i < 2:
            await ctx.send(f"Score : toi {wins}/3")
    await ctx.send(f"🏁 Résultat : toi {wins}/3" + (" — tu gagnes !" if wins >= 2 else " — je gagne."))


async def play_choisir_son_aventure(ctx):
    # mini aventure interactive
    await ctx.send(
        "📖 **Choisis ton aventure**\nTu marches dans une forêt sombre. Deux chemins s'offrent :\n"
        "1️⃣ Prendre le sentier à gauche\n2️⃣ Prendre le sentier à droite\n"
        "Envoie `1` ou `2`."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip() == "1":
        await ctx.send("🌲 Tu découvres une clairière avec une fontaine magique. Tu bois et gagnes +10 points d'énergie !")
    else:
        await ctx.send("🕳️ Tu tombes dans un trou... mais tu atterris sur un lit de feuilles. Peur, mais pas de blessure !")


async def play_lettre_chinoise(ctx):
    # Alias du petit bac mais sur une seule lettre
    letter = random.choice("ABCDEFGHIJKLMNOPRSTUV")
    await ctx.send(
        f"🔤 **Le mot à {letter}**\nEnvoie un mot commençant par {letter}. "
        "Le premier valide gagne le point !"
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip().lower().startswith(letter.lower()):
        await ctx.send(f"✅ `{m.content.strip()}` commence bien par {letter} — point gagné !")
    else:
        await ctx.send(f"❌ `{m.content.strip()}` ne commence pas par {letter}.")


async def play_quiz_live(ctx):
    # une question simple générique
    questions = [
        ("Combien font 7 x 8 ?", "56"),
        ("Quelle est la capitale du Japon ?", "tokyo"),
        ("Quel est le plus grand océan ?", "pacifique"),
        ("Combien de mois y a-t-il dans une année ?", "12"),
        ("Quel est le contraire de chaud ?", "froid"),
        ("Combien de jours dans une semaine ?", "7"),
    ]
    q, a = random.choice(questions)
    await ctx.send(f"⚡ **Question éclair**\n{q}\nEnvoie ta réponse.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. Réponse : {a}.")
    if m.content.strip().lower() == a:
        await ctx.send("✅ Bonne réponse !")
    else:
        await ctx.send(f"❌ La réponse était : {a}.")


_more_games = [
    Game(name="memoire_pair", title="Mémoire (paires)", category="Réflexe",
         description="Retrouve les 8 paires d'émojis cachées.",
         play=play_memoire_pair, aliases=["memoire_paires"], duration="2-3 min"),
    Game(name="est_premier", title="Est-ce premier ?", category="Maths",
         description="Dis si un nombre est premier.",
         play=play_est_premier, aliases=["premier"], duration="30 s"),
    Game(name="suite_nombres", title="Suite de nombres", category="Maths",
         description="Trouve le nombre suivant dans une suite.",
         play=play_triangle_arithmetique, aliases=["suite_nb", "triangulaire"], duration="1 min"),
    Game(name="chifoumi_v2", title="Chifoumi (best of 3)", category="Ambiance",
         description="Pierre-feuille-ciseaux en 3 manches.",
         play=play_caillou_papier_ciseaux_v2, aliases=["pfc_v2", "chifoumi2"], duration="1 min"),
    Game(name="aventure", title="Choisis ton aventure", category="Fête",
         description="Une mini-aventure à choix multiples.",
         play=play_choisir_son_aventure, aliases=["histoire_interactive"], duration="1 min"),
    Game(name="lettre_chinoise", title="Le mot à XX", category="Mots",
         description="Envoie un mot commençant par une lettre imposée.",
         play=play_lettre_chinoise, aliases=["lettre_precise"], duration="30 s"),
    Game(name="question_eclair", title="Question éclair", category="Quiz",
         description="Une question de culture générale rapide.",
         play=play_quiz_live, aliases=["eclair", "flash"], duration="30 s"),
]

for g in _more_games:
    game_registry.register(g)
