"""Jeux de maths : calcul mental, suites, opérations..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry


async def play_calcul_mental(ctx):
    a = random.randint(12, 99)
    b = random.randint(12, 99)
    op = random.choice(["+", "-", "×"])
    if op == "+":
        answer = a + b
        text = f"{a} + {b}"
    elif op == "-":
        if a < b:
            a, b = b, a
        answer = a - b
        text = f"{a} - {b}"
    else:
        b = random.randint(2, 12)
        answer = a * b
        text = f"{a} × {b}"
    await ctx.send(f"🧮 **Calcul mental**\nCombien font **{text}** ?")
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La réponse était **{answer}**.")
    try:
        user = int(m.content)
    except ValueError:
        return await ctx.send("❌ Envoie un nombre.")
    if user == answer:
        await ctx.send("🎉 Exactement, bravo !")
    else:
        await ctx.send(f"❌ Raté. La réponse était **{answer}**.")


async def play_sequence(ctx):
    # suite arithmétique de raison r, on demande le terme manquant
    start = random.randint(1, 20)
    r = random.randint(2, 7)
    seq = [start + i * r for i in range(5)]
    missing_idx = random.randint(1, 3)
    shown = list(seq)
    shown[missing_idx] = "?"
    await ctx.send(
        f"🔢 **Suite logique**\nTrouve le nombre manquant : "
        f"{', '.join(str(x) for x in shown)}\nEnvoie ta réponse."
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. Le nombre manquant était **{seq[missing_idx]}**.")
    try:
        user = int(m.content)
    except ValueError:
        return await ctx.send("❌ Envoie un nombre.")
    if user == seq[missing_idx]:
        await ctx.send("✅ Parfait, la suite est correcte !")
    else:
        await ctx.send(f"❌ Le nombre manquant était **{seq[missing_idx]}**.")


async def play_operations_rapides(ctx):
    score = 0
    await ctx.send(
        "⚡ **Opérations rapides**\n10 questions, réponds le plus vite possible !\n"
        "Envoie le nombre de chaque opération."
    )
    for i in range(10):
        a = random.randint(5, 50)
        b = random.randint(5, 50)
        op = random.choice(["+", "-"])
        if op == "+":
            answer = a + b
            text = f"{a} + {b}"
        else:
            if a < b:
                a, b = b, a
            answer = a - b
            text = f"{a} - {b}"
        await ctx.send(f"**Q{i + 1}/10** : {text} = ?")
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            if int(m.content) == answer:
                score += 1
                await ctx.send("✅")
            else:
                await ctx.send(f"❌ ({answer})")
        except ValueError:
            await ctx.send("❌ Envoie un nombre.")
    await ctx.send(f"🏁 Score final : **{score}/10** !")


_math_games = [
    Game(name="calcul_mental", title="Calcul mental", category="Maths",
         description="Résous une opération mentale au hasard.",
         play=play_calcul_mental, aliases=["calcul"], duration="1 min"),
    Game(name="suite_logique", title="Suite logique", category="Maths",
         description="Trouve le nombre manquant dans une suite arithmétique.",
         play=play_sequence, aliases=["suite", "sequence"], duration="1 min"),
    Game(name="operations_rapides", title="Opérations rapides", category="Maths",
         description="10 opérations à résoudre rapidement.",
         play=play_operations_rapides, aliases=["rapide_maths", "operations"], duration="2-3 min"),
]

for g in _math_games:
    game_registry.register(g)
