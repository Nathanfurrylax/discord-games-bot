"""Jeux de mots : pendu, anagrammes, mot le plus long, petit bac..."""

from __future__ import annotations

import random

import discord

import games.utils as utils
from games.base import Game
from games.registry import game_registry

WORDS = [
    "chat", "chien", "arbre", "maison", "soleil", "lune", "pluie", "neige",
    "ordinateur", "telephone", "ecran", "clavier", "souris", "internet",
    "banane", "abricot", "cerise", "datte", "kiwi", "mangue", "orange", "poire",
    "girafe", "elephant", "lion", "tigre", "zebre", "singe", "panda", "koala",
    "avion", "train", "voiture", "velo", "bateau", "fusee", "helicoptere",
    "chocolat", "vanille", "fraise", "caramel", "noisette", "cafe", "the",
    "montagne", "ocean", "desert", "foret", "riviere", "volcan", "glacier",
    "boulangerie", "bibliotheque", "hopital", "ecole", "parc", "marche",
    "pyramide", "colisee", "tour", "chateau", "pont", "phare",
    "dragon", "phoenix", "licorne", "griffon", "sirene", "cyclopse",
    "elephant", "hippopotame", "crocodile", "rhinoceros", "gazelle",
    "artiste", "musicien", "peintre", "sculpteur", "poete", "ecrivain",
    "champignon", "tomate", "concombre", "courgette", "aubergine",
    "papillon", "libellule", "coccinelle", "abeille", "fourmi",
    "guitare", "piano", "violon", "trompette", "batterie", "flute",
    "sport", "football", "basket", "tennis", "rugby", "handball",
]

_ACCENTS = str.maketrans({"é": "e", "è": "e", "ê": "e", "à": "a", "â": "a",
                          "î": "i", "ô": "o", "û": "u", "ù": "u", "ç": "c"})


def _normalize(s: str) -> str:
    return s.lower().translate(_ACCENTS).strip()


# ---------------------------------------------------------------------------
# PENDU
# ---------------------------------------------------------------------------

HANGMAN_STAGES = [
    "```\n  +---+\n      |\n      |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n      |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n  |   |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n /|   |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n /|\\  |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n /|\\  |\n /    |\n      |\n      |\n=========```",
    "```\n  +---+\n  O   |\n /|\\  |\n / \\  |\n      |\n      |\n=========```",
]


async def play_pendu(ctx):
    word = random.choice(WORDS)
    guess = ["_" if ch != "-" else "-" for ch in word]
    wrong = 0
    used = set()
    await ctx.send(
        f"😵 **Pendu** — {len(word)} lettres.\n"
        f"{HANGMAN_STAGES[0]}\n{' '.join(guess)}\n"
        "Envoie une lettre ou un mot complet."
    )
    while wrong < 6:
        m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé. Le mot était : `" + word + "`")
        ans = _normalize(m.content)
        if len(ans) == 1 and ans.isalpha():
            if ans in used:
                await ctx.send("⏩ Lettre déjà essayée.")
                continue
            used.add(ans)
            if ans in _normalize(word):
                for i, ch in enumerate(_normalize(word)):
                    if ch == ans:
                        guess[i] = ch
                await ctx.send(f"✅ **{ans}** est dans le mot !\n{' '.join(guess)}")
            else:
                wrong += 1
                await ctx.send(
                    f"❌ **{ans}** n'y est pas.\n{HANGMAN_STAGES[wrong]}\n{' '.join(guess)}"
                )
        elif len(ans) == len(word) and ans == _normalize(word):
            await ctx.send(f"🎉 **Bravo ! Le mot était `{word}`.**")
            return
        else:
            await ctx.send("Envoie une lettre ou le mot complet.")
        if "_" not in guess:
            await ctx.send(f"🎉 **Tu as trouvé : `{word}` !**")
            return
    await ctx.send(f"💀 Pendu ! Le mot était **`{word}`**.")


# ---------------------------------------------------------------------------
# ANAGRAMMES
# ---------------------------------------------------------------------------

async def play_anagrammes(ctx):
    word = random.choice([w for w in WORDS if len(w) >= 4])
    shuffled = list(word)
    random.shuffle(shuffled)
    anagram = "".join(shuffled)
    await ctx.send(
        f"🔀 **Anagrammes**\nTrouve le mot : **`{anagram}`**\n"
        "Envoie ta réponse (sans accents)."
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. C'était `{word}`.")
    if _normalize(m.content) == _normalize(word):
        await ctx.send(f"🎉 Exactement, `{word}` ! Bien joué.")
    else:
        await ctx.send(f"😅 Ce n'était pas ça. La réponse était `{word}`.")


async def play_lettres_melangees(ctx):
    # comme anagrammes mais avec indice de catégorie
    word = random.choice(WORDS)
    shuffled = list(word)
    random.shuffle(shuffled)
    await ctx.send(
        f"🔠 **Lettres mélangées**\nReconstitue : **`{''.join(shuffled)}`**\n"
        "Envoie ta réponse."
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. C'était `{word}`.")
    if _normalize(m.content) == _normalize(word):
        await ctx.send(f"🎉 Parfait, `{word}` !")
    else:
        await ctx.send(f"😅 Raté, la réponse était `{word}`.")


# ---------------------------------------------------------------------------
# MOT LE PLUS LONG
# ---------------------------------------------------------------------------

async def play_mot_long(ctx):
    letters = random.sample("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 9)
    await ctx.send(
        f"📏 **Mot le plus long**\nAvec ces lettres **`{' '.join(letters)}`**, "
        "forme le mot le plus long possible.\n"
        "Envoie ton mot (un seul essai)."
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    ans = _normalize(m.content)
    valid = all(letter in letters or letter.lower() in "eaiou" for letter in ans)
    # simplification : on accepte les mots valides (aucun dictionnaire intégré)
    if valid and len(ans) >= 3:
        await ctx.send(f"✅ Mot de **{len(ans)}** lettres accepté. Bien joué !")
    else:
        await ctx.send("ℹ️ Assure-toi d'utiliser les lettres proposées (min 3).")


# ---------------------------------------------------------------------------
# PETIT BAC
# ---------------------------------------------------------------------------

CATEGORIES_BAC = ["Prénom", "Ville", "Animal", "Métier", "Fruit", "Couleur", "Marque", "Sport"]


async def play_petit_bac(ctx):
    letter = random.choice("ABCDEFGHIJKLMNOPRSTUV")
    await ctx.send(
        f"📝 **Petit Bac**\nLettre : **`{letter}`**\n"
        f"Catégories : {', '.join(CATEGORIES_BAC)}\n"
        "Envoie tes réponses séparées par des virgules (ex : `Paul, Paris, Panda, ...`)."
    )
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    answers = [a.strip() for a in m.content.split(",")]
    filled = sum(1 for a in answers if a and _normalize(a).startswith(letter.lower()))
    await ctx.send(
        f"📊 Tu as rempli **{filled}** catégorie(s) avec la lettre {letter}. "
        f"Score : {filled}/{len(CATEGORIES_BAC)}"
    )


# ---------------------------------------------------------------------------
# SHIRITORI (mots chaînés)
# ---------------------------------------------------------------------------

async def play_shiritori(ctx):
    used = []
    current = random.choice(WORDS)
    used.append(current)
    await ctx.send(
        f"🔗 **Shiritori**\nJe commence : **`{current}`**\n"
        "Envoie un mot commençant par la dernière lettre du mot précédent."
    )
    for _ in range(20):
        m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé. Tu perds ce tour.")
        ans = _normalize(m.content)
        if not ans:
            await ctx.send("Envoie un mot.")
            continue
        if ans in used:
            await ctx.send("❌ Mot déjà utilisé !")
            continue
        if ans[0] != current[-1]:
            await ctx.send(
                f"❌ Ton mot doit commencer par **`{current[-1]}`**."
            )
            continue
        used.append(ans)
        current = ans
        # bot replies with a known word ending with last letter
        next_word = random.choice([w for w in WORDS if w[0] == current[-1] and w not in used])
        used.append(next_word)
        current = next_word
        await ctx.send(f"🤖 `{next_word}`\nÀ toi (mot commençant par `{current[-1]}`).")
    await ctx.send("🛑 Fin de partie. Bon score !")


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------

_word_games = [
    Game(
        name="pendu",
        title="Pendu",
        category="Mots",
        description="Devine le mot caché lettre par lettre avant d'être pendu.",
        play=play_pendu,
        aliases=["hangman", "pendue"],
        duration="3-4 min",
    ),
    Game(
        name="anagrammes",
        title="Anagrammes",
        category="Mots",
        description="Retrouve le mot à partir de lettres mélangées.",
        play=play_anagrammes,
        aliases=["anagramme"],
        duration="1 min",
    ),
    Game(
        name="lettres_melangees",
        title="Lettres mélangées",
        category="Mots",
        description="Reconstitue le mot à partir de lettres en désordre.",
        play=play_lettres_melangees,
        aliases=["melange", "scramble"],
        duration="1 min",
    ),
    Game(
        name="mot_plus_long",
        title="Mot le plus long",
        category="Mots",
        description="Forme le mot le plus long avec 9 lettres tirées au sort.",
        play=play_mot_long,
        aliases=["motpluslong", "longest_word"],
        duration="1-2 min",
    ),
    Game(
        name="petit_bac",
        title="Petit Bac",
        category="Mots",
        description="Remplis les catégories avec une lettre imposée.",
        play=play_petit_bac,
        aliases=["bac", "petitbac"],
        duration="1-2 min",
    ),
    Game(
        name="shiritori",
        title="Shiritori",
        category="Mots",
        description="Enchaîne les mots : chaque mot commence par la dernière lettre du précédent.",
        play=play_shiritori,
        aliases=["chaine_mots", "shiritori_fr"],
        duration="2-3 min",
    ),
]

for g in _word_games:
    game_registry.register(g)
