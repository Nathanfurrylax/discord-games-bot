"""Jeux de réflexe : réaction, mémoire, rapidité..."""

from __future__ import annotations

import asyncio
import random
import time

import games.utils as utils
from games.base import Game
from games.registry import game_registry


async def play_test_reflexe(ctx):
    await ctx.send("⚡ **Test de réflexe**\nJe vais dire GO, clique sur 🟢 le plus vite possible !")
    await asyncio.sleep(random.uniform(2, 5))
    start = time.time()
    msg = await ctx.send("**GO !** 🟢")
    await msg.add_reaction("🟢")
    def check(reaction, user):
        return user == ctx.author and str(reaction.emoji) == "🟢"
    try:
        await ctx.bot.wait_for("reaction_add", timeout=10, check=check)
        elapsed = round(time.time() - start, 3)
        await ctx.send(f"⚡ **{elapsed}s** ! Impressionnant !")
    except asyncio.TimeoutError:
        await ctx.send("😴 Trop lent ! (10s max)")


async def play_simon(ctx):
    sequence = []
    await ctx.send(
        "🎹 **Simon**\nRépète la séquence de couleurs. Réagis avec la réaction "
        "correspondante : 🔴 🟡 🔵 🟢."
    )
    colors = ["🔴", "🟡", "🔵", "🟢"]
    msg = await ctx.send("Séquence : (aucune)")
    for turn in range(10):
        sequence.append(random.choice(colors))
        display = " ".join(sequence)
        await ctx.send(f"Séquence : {display}")
        # réponse en réactions
        for i, expected in enumerate(sequence):
            res = await utils.wait_reaction(ctx, msg, colors, timeout=15, allowed=[ctx.author.id])
            if res is None:
                return await ctx.send(
                    f"⏱️ Temps écoulé. Tu as tenu **{turn}** tours !"
                )
            if res != expected:
                return await ctx.send(
                    f"❌ Mauvaise réaction ! Tu as tenu **{turn}** tours (séquence atteinte : {turn})."
                )
        await ctx.send(f"✅ Tour {turn + 1} validé !")
        msg = await ctx.send("Continue ! 🟢")
    await ctx.send("🏆 **Score parfait, 10 tours !** Incroyable mémoire.")


async def play_vitesse_frappe(ctx):
    words = ["banane", "ordinateur", "chat", "soleil", "mer", "maison",
             "arbre", "livre", "nuage", "montagne", "fleuve", "forêt"]
    word = random.choice(words)
    await ctx.send(f"⌨️ **Vitesse de frappe**\nTape le mot **`{word}`** le plus vite possible !")
    start = time.time()
    m = await utils.wait_text(ctx, timeout=20, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Trop lent !")
    elapsed = round(time.time() - start, 2)
    if m.content.strip().lower() == word:
        await ctx.send(f"⚡ **{elapsed}s** — Parfait, mot bien tapé !")
    else:
        await ctx.send(f"❌ Pas le bon mot (en {elapsed}s).")


async def play_rapide_oui(ctx):
    # questions oui/non à répondre vite
    questions = [
        ("Le ciel est-il bleu ?", True), ("Le feu est-il froid ?", False),
        ("L'eau gèle-t-elle à 0°C ?", True), ("Un chat miaule-t-il ?", True),
        ("Les poissons marchent-ils ?", False), ("Le soleil est-il une planète ?", False),
        ("2+2=4 ?", True), ("Une semaine a-t-elle 8 jours ?", False),
        ("Paris est-il en France ?", True), ("Les pingouins volent-ils ?", False),
    ]
    score = 0
    await ctx.send("⚡ **Rapide oui/non**\nRéponds `oui` ou `non` à 8 questions.")
    for i, (q, ans) in enumerate(random.sample(questions, 8)):
        await ctx.send(f"**Q{i+1}/8** : {q}")
        m = await utils.wait_text(ctx, timeout=15, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send(f"⏱️ Temps écoulé. Score : {score}/8.")
        val = m.content.strip().lower() in ("oui", "o", "yes", "true", "1", "vrai")
        if val == ans:
            score += 1
            await ctx.send("✅")
        else:
            await ctx.send("❌")
    await ctx.send(f"🏁 Score final : **{score}/8** !")


async def play_sequence_memoire(ctx):
    seq = [random.randint(1, 9) for _ in range(5)]
    await ctx.send(
        f"🧠 **Séquence mémoire**\nMémorise : **{' '.join(map(str, seq))}**\n"
        "Maintenant, envoie la séquence dans l'ordre (5 chiffres)."
    )
    await asyncio.sleep(5)
    await ctx.send("Réponds maintenant !")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    guess = m.content.strip().replace(" ", "")
    if guess == "".join(map(str, seq)):
        await ctx.send("🎉 **Parfait, mémoire d'éléphant !**")
    else:
        await ctx.send(f"😅 La séquence était : {' '.join(map(str, seq))}.")


_reaction_games = [
    Game(name="test_reflexe", title="Test de réflexe", category="Réflexe",
         description="Clique sur 🟢 dès que le bot dit GO.",
         play=play_test_reflexe, aliases=["reflexe", "reflex"], duration="30 s"),
    Game(name="simon", title="Simon", category="Réflexe",
         description="Répète la séquence de couleurs qui s'allonge.",
         play=play_simon, aliases=["simon_dit"], duration="2-3 min"),
    Game(name="vitesse_frappe", title="Vitesse de frappe", category="Réflexe",
         description="Tape le mot affiché le plus vite possible.",
         play=play_vitesse_frappe, aliases=["frappe", "typing"], duration="30 s"),
    Game(name="rapide_oui", title="Rapide oui/non", category="Réflexe",
         description="Réponds vite à 8 affirmations oui/non.",
         play=play_rapide_oui, aliases=["rapide", "oui_non"], duration="1-2 min"),
    Game(name="sequence_memoire", title="Séquence mémoire", category="Réflexe",
         description="Mémorise une séquence de chiffres et restitue-la.",
         play=play_sequence_memoire, aliases=["memoire", "memory_seq"], duration="1 min"),
]

for g in _reaction_games:
    game_registry.register(g)
