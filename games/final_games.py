"""Jeux finaux pour garantir >100 jeux au catalogue."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

async def play_alphabet(ctx):
    # récite l'alphabet en énigme
    letter = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    await ctx.send(
        f"🔤 **Alphabet**\nQuelle lettre vient juste après **{letter}** ?\n"
        "Envoie la lettre."
    )
    nxt = chr(ord(letter) + 1)
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La réponse était {nxt}.")
    if m.content.strip().upper() == nxt:
        await ctx.send("✅ Exact !")
    else:
        await ctx.send(f"❌ La réponse était {nxt}.")


async def play_countdown(ctx):
    # compte à rebours
    start = random.randint(10, 20)
    await ctx.send(f"⏳ **Compte à rebours**\nRécite le compte à rebours de {start} à 0 aussi vite que possible.\nEnvoie la séquence entière. (Ex : 5 4 3 2 1 0)")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    nums = [int(x) for x in m.content.split() if x.isdigit()]
    expected = list(range(start, -1, -1))
    if nums == expected:
        await ctx.send(f"🎉 Parfait, {start}→0 correct !")
    else:
        await ctx.send(f"😅 La bonne séquence était {start}→0.")


async def play_pierre_feuille_ciseaux_lancer(ctx):
    # jet de dé résolu en pierre feuille ciseaux
    choices = ["pierre", "feuille", "ciseaux"]
    await ctx.send("🎲 **PFC au dé**\nLance le dé : 1-2 pierre, 3-4 feuille, 5-6 ciseaux. Le bot fait pareil.")
    d1, d2 = random.randint(1, 6), random.randint(1, 6)
    def to_pfc(d):
        return choices[(d - 1) // 2]
    p, b = to_pfc(d1), to_pfc(d2)
    await ctx.send(f"Toi : `{d1}` → {p} | Moi : `{d2}` → {b}")
    beats = {"pierre": "ciseaux", "feuille": "pierre", "ciseaux": "feuille"}
    if p == b:
        await ctx.send("🤝 Égalité.")
    elif beats[p] == b:
        await ctx.send("🏆 Tu gagnes !")
    else:
        await ctx.send("🤖 Je gagne.")


async def play_phrase_impossible(ctx):
    # construis une phrase
    await ctx.send(
        "✍️ **Phrase impossible**\nEnvoie une phrase contenant les mots `banane` et `vaisseau spatial`.\n"
        "Un seul essai, sois créatif !"
    )
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    phrase = m.content.strip().lower()
    if "banane" in phrase and "vaisseau" in phrase:
        await ctx.send("🎉 Mots trouvés ! Phrase excellente.")
    else:
        await ctx.send("ℹ️ Il faut inclure `banane` et `vaisseau spatial`. Réessaie !")


async def play_mot_interdit(ctx):
    # ne dis pas le mot interdit
    interdit = random.choice(["oui", "non", "peut-être", "parce que"])
    await ctx.send(
        f"🚫 **Mot interdit**\nLe mot à éviter est **`{interdit}`**.\n"
        "Réponds à ma question sans dire ce mot. Envoie `?` pour recevoir une question."
    )
    questions = [
        "Quel est ton plat préféré ?", "Où aimerais-tu voyager ?",
        "Quel est ton film préféré ?", "Que fais-tu ce week-end ?",
        "Quel est ton animal préféré ?", "Qu'aimerais-tu apprendre ?",
    ]
    q = random.choice(questions)
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    await ctx.send(f"Question : {q}")
    m2 = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m2 is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if interdit in m2.content.strip().lower():
        await ctx.send(f"❌ Tu as dit « {interdit} » ! Le mot interdit t'a piégé.")
    else:
        await ctx.send("✅ Bravo, tu as évité le mot interdit !")


async def play_sherlock(ctx):
    # déduction simple
    suspects = ["Mme La Source", "M. Le Vent", "Mme La Lune", "M. L'Ombre"]
    room = random.choice(["la cuisine", "le salon", "la bibliothèque", "le jardin"])
    weapon = random.choice(["le chandelier", "la corde", "le couteau", "la statuette"])
    culprit = random.choice(suspects)
    await ctx.send(
        "🔍 **Sherlock**\nUn mystère ! Le meurtre a eu lieu dans "
        f"**{room}** avec **{weapon}**.\n"
        f"Qui est le coupable ? Choisis : {', '.join(suspects)}.\nEnvoie ton choix."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. Le coupable était {culprit}.")
    if culprit.split(" ")[1].lower() in m.content.strip().lower():
        await ctx.send(f"🎉 Élémentaire ! {culprit} est bien le coupable, tout concorde.")
    else:
        await ctx.send(f"🔔 Fausse piste ! L'enquête révèle que c'était {culprit}.")


_final_games = [
    Game(name="alphabet", title="Alphabet", category="Mots",
         description="Quelle lettre vient après celle affichée ?",
         play=play_alphabet, aliases=["lettre_suivante"], duration="30 s"),
    Game(name="countdown", title="Compte à rebours", category="Maths",
         description="Récite la séquence de N à 0 rapidement.",
         play=play_countdown, aliases=["compte_rebours"], duration="1 min"),
    Game(name="pfc_au_de", title="PFC au dé", category="Dés",
         description="Pierre-feuille-ciseaux résolu par un lancer de dé.",
         play=play_pierre_feuille_ciseaux_lancer, aliases=["pfcde"], duration="30 s"),
    Game(name="phrase_impossible", title="Phrase impossible", category="Mots",
         description="Compose une phrase avec des mots imposés.",
         play=play_phrase_impossible, aliases=["phrase"], duration="1 min"),
    Game(name="mot_interdit", title="Mot interdit", category="Mots",
         description="Réponds sans prononcer le mot interdit.",
         play=play_mot_interdit, aliases=["interdit"], duration="1 min"),
    Game(name="sherlock", title="Sherlock", category="Fête",
         description="Résous un petit mystère en désignant le coupable.",
         play=play_sherlock, aliases=["mystere_sherlock"], duration="1 min"),
]

for g in _final_games:
    game_registry.register(g)
