"""Jeux variés supplémentaires pour compléter le catalogue >100."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# MOTS CHAÎNÉS / TABOU / ASSOCIATIONS
# ---------------------------------------------------------------------------

async def play_tabou(ctx):
    words = [
        "pomme", "voiture", "chat", "ordinateur", "plage", "école", "hiver",
        "chocolat", "football", "musique", "montagne", "livre", "vacances",
        "anniversaire", "chanson", "soleil", "pizza", "train",
    ]
    word = random.choice(words)
    await ctx.send(
        f"🚫 **Tabou**\nLe mot à faire deviner est **`{word}`**.\n"
        "Décris-le sans utiliser le mot lui-même ni ses dérivés. "
        "Les autres joueurs doivent deviner."
    )


async def play_associations(ctx):
    seed = random.choice(["mer", "nuit", "feu", "fleur", "voyage", "travail",
                          "famille", "pluie", "fête", "sport", "musique", "faim"])
    await ctx.send(
        f"🧠 **Associations**\nLe mot de départ est **`{seed}`**.\n"
        "Envoie le premier mot qui te vient à l'esprit !"
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Pas de réponse.")
    await ctx.send(f"💡 **{seed}** → **{m.content.strip()}**... Intéressant !")


async def play_bac_two(ctx):
    # Variante : un mot par catégorie avec lettre aléatoire
    letter = random.choice("ABCDEFGHIJKLMNOPRSTUVZ")
    cats = ["Animal", "Pays", "Prénom", "Fruit", "Métier", "Couleur"]
    await ctx.send(
        f"📝 **Petit Bac Express**\nLettre **`{letter}`** — "
        f"Catégories : {', '.join(cats)}\n"
        "Envoie tes réponses séparées par des virgules (ex : `Ane, Allemagne, ...`)."
    )
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    answers = [a.strip() for a in m.content.split(",")]
    filled = sum(1 for a in answers if a and a.lower().startswith(letter.lower()))
    await ctx.send(f"📊 {filled}/{len(cats)} catégories remplies avec la lettre {letter}.")


async def play_palindrome(ctx):
    words = ["radar", "kayak", "été", "ressasser", "elle", "ici", "gag",
             "papa", "non", "tôt", "élan réfléchi (pas un palindrome)"]
    word = random.choice([w for w in words if w == w[::-1]])
    await ctx.send(
        f"🔄 **Palindrome**\nCombien font **`{word}`** à l'envers ?\n"
        f"Réponse : `{word[::-1]}` — c'est un palindrome !"
    )


async def play_anagramme_vite(ctx):
    base = random.choice(["pomme", "arbre", "maison", "école", "fleur", "chien",
                          "ciel", "rivière", "fromage", "guitare"])
    shuffled = list(base)
    random.shuffle(shuffled)
    await ctx.send(
        f"⚡ **Anagramme express**\nReconstitue le mot : **`{''.join(shuffled)}`**\n"
        "Envoie ta réponse."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. C'était `{base}`.")
    if m.content.strip().lower() == base:
        await ctx.send(f"🎉 Parfait, `{base}` !")
    else:
        await ctx.send(f"😅 C'était `{base}`.")


async def play_chaos_mots(ctx):
    words = random.sample(["soleil", "pluie", "vent", "mer", "montagne", "forêt",
                           "désert", "rivière", "volcan", "glacier"], 4)
    await ctx.send(
        f"🌪️ **Chaos de mots**\nClasse ces mots de l'objet le plus chaud au plus froid :\n"
        f"{', '.join(words)}\nEnvoie ta réponse dans l'ordre."
    )
    # Simplification : réponse libre
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Pas de réponse.")
    await ctx.send("✅ Ordre reçu ! (Vérification simplifiée — discutez-en !)")


async def play_histoire_communes(ctx):
    words = random.sample(["chat", "lune", "château", "trésor", "forêt", "sorcier",
                           "rivière", "chevalier", "fée", "dragon"], 5)
    await ctx.send(
        f"📖 **Histoire commune**\nCompose une phrase avec ces mots :\n"
        f"{', '.join(words)}\nEnvoie ta création !"
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Pas de réponse.")
    await ctx.send(f"✨ Chaque phrase est une aventure ! (Aucun jugement ici !)")


async def play_comment_plutot(ctx):
    # variante "plutôt" avec choix
    pairs = [
        ("être riche mais malheureux", "être pauvre mais heureux"),
        ("voyager en avion", "voyager en bateau"),
        ("avoir un chien", "avoir un chat"),
        ("lire un livre", "regarder un film"),
        ("manger sucré", "manger salé"),
        ("vivre en ville", "vivre à la campagne"),
    ]
    a, b = random.choice(pairs)
    await ctx.send(
        f"🤔 **Plutôt...**\n1️⃣ {a}\n2️⃣ {b}\n"
        "Réagis avec 1️⃣ ou 2️⃣ (ou envoie `1` ou `2`)."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        await ctx.send("⏱️ Pas de choix... les deux c'est bien !")
    else:
        await ctx.send("Choix noté ! Bonne chance pour convaincre les autres 👍")


_extra_games = [
    Game(name="tabou", title="Tabou", category="Mots",
         description="Fais deviner un mot sans le prononcer.",
         play=play_tabou, aliases=["mots_interdits"], duration="2 min"),
    Game(name="associations", title="Associations d'idées", category="Mots",
         description="Donne le premier mot qui te vient à l'esprit.",
         play=play_associations, aliases=["association"], duration="30 s"),
    Game(name="petit_bac_express", title="Petit Bac Express", category="Mots",
         description="Remplis 6 catégories avec une lettre tirée au sort.",
         play=play_bac_two, aliases=["bacexpress"], duration="1 min"),
    Game(name="palindrome", title="Palindrome", category="Mots",
         description="Découvre des mots qui se lisent dans les deux sens.",
         play=play_palindrome, aliases=["palindromes"], duration="30 s"),
    Game(name="anagramme_express", title="Anagramme express", category="Mots",
         description="Reconstitue rapidement le mot mélangé.",
         play=play_anagramme_vite, aliases=["anagrammevite"], duration="30 s"),
    Game(name="chaos_mots", title="Chaos de mots", category="Mots",
         description="Classe des mots selon un critère logique.",
         play=play_chaos_mots, aliases=["chaos"], duration="1 min"),
    Game(name="histoire_commune", title="Histoire commune", category="Mots",
         description="Compose une phrase avec des mots imposés.",
         play=play_histoire_communes, aliases=["histoire"], duration="1 min"),
    Game(name="plutot", title="Plutôt...", category="Fête",
         description="Choisis entre deux options impossibles.",
         play=play_comment_plutot, aliases=["plutot_que"], duration="30 s"),
]

for g in _extra_games:
    game_registry.register(g)
