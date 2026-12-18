"""Devinettes, énigmes et charades."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

RIDDLES = [
    ("Je suis jaune quand je suis mûr, et les singes m'adorent. Qui suis-je ?", "banane"),
    ("J'ai des dents mais je ne mords pas. Qui suis-je ?", "peigne"),
    ("Plus je suis grand, moins tu me vois. Qui suis-je ?", "secret"),
    ("Je peux traverser une rivière sans me mouiller. Qui suis-je ?", "pont"),
    ("Je suis toujours devant toi mais tu ne peux jamais m'atteindre en marchant. Qui suis-je ?", "horizon"),
    ("Je monte et je descends mais je ne bouge jamais. Qui suis-je ?", "escalier"),
    ("J'ai des yeux mais je ne peux pas voir. Qui suis-je ?", "pomme de terre"),
    ("Je suis léger comme une plume, mais l'homme le plus fort ne peut pas me tenir longtemps. Qui suis-je ?", "souffle"),
    ("Je suis plein de trous mais je retiens l'eau. Qui suis-je ?", "eponge"),
    ("Je commence par un E, je finis par un E, mais je ne contiens qu'une seule lettre. Qui suis-je ?", "enveloppe"),
    ("Tout le monde me veut, mais personne ne veut me donner. Qui suis-je ?", "conseil"),
    ("Je suis fait pour marcher, mais je ne bouge jamais. Qui suis-je ?", "chaussure"),
    ("Qui peut courir mais jamais marcher ?", "riviere"),
    ("Je suis grand quand je suis jeune, et petit quand je suis vieux. Qui suis-je ?", "bougie"),
    ("J'ai une tête, un pied, mais pas de corps. Qui suis-je ?", "clou"),
    ("Je parle toutes les langues mais je n'ai pas de bouche. Qui suis-je ?", "echo"),
    ("Plus tu m'enlèves, plus je deviens grand. Qui suis-je ?", "trou"),
    ("Je suis moitié dans le ciel, moitié dans la terre. Qui suis-je ?", "arc-en-ciel"),
    ("Je suis au début de la nuit, à la fin du matin, et deux fois dans la semaine. Qui suis-je ?", "lettre n"),
    ("J'ai un cou mais pas de tête, des bras mais pas de mains. Qui suis-je ?", "chemise"),
]

CHARADES = [
    ("Mon premier est un animal qui aboie. Mon second est une boisson chaude. Mon tout est un métier.", "chien + thé = chimiste"),
    ("Mon premier est le contraire de chaud. Mon second est une note de musique. Mon tout est un vêtement.", "froid + la = fringue"),
    ("Mon premier est le nombre 4. Mon second est le contraire de haut. Mon tout est un moyen de transport.", "quatre + bas = autobus"),
    ("Mon premier est une couleur. Mon second est le contraire de dur. Mon tout est un fruit.", "orange + mou = ormeau"),
    ("Mon premier est un métal précieux. Mon second est une boisson. Mon tout est un lieu de culte.", "or + église = lac"),
]

ENIGMES = [
    ("Trois hommes se baignent dans une piscine. Le premier est Suisse, le second est Belge, le troisième est le père du second mais pas le mari de sa mère. Qui est-il ?", "le beau-père"),
    ("Un agriculteur a 17 moutons. Sauf 9, tous s'enfuient. Combien en reste-t-il ?", "9"),
    ("Qu'est-ce qui a 4 pieds le matin, 2 à midi et 3 le soir ?", "l'homme"),
    ("Si tu me donnes à manger, je vis ; si tu me donnes à boire, je meurs. Qui suis-je ?", "le feu"),
    ("Je peux être brisé sans être tenu. Qui suis-je ?", "une promesse"),
]


async def _play_riddle_generic(ctx, bank, label):
    riddle, answer = random.choice(bank)
    await ctx.send(f"🧠 **{label}**\n{riddle}\nEnvoie ta réponse.")
    m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La réponse était : **{answer}**.")
    # normalisation simple
    norm = m.content.strip().lower().replace("é", "e").replace("è", "e").replace("ê", "e")
    ans_norm = answer.lower().replace("é", "e").replace("è", "e")
    if norm == ans_norm or answer.lower() in norm:
        await ctx.send("🎉 **Bonne réponse !**")
    else:
        await ctx.send(f"❌ Raté. La réponse était : **{answer}**.")


async def play_devinettes(ctx):
    await _play_riddle_generic(ctx, RIDDLES, "Devinettes")


async def play_charades(ctx):
    await _play_riddle_generic(ctx, CHARADES, "Charades")


async def play_enigmes(ctx):
    await _play_riddle_generic(ctx, ENIGMES, "Énigmes")


_riddle_games = [
    Game(name="devinettes", title="Devinettes", category="Devinettes",
         description="Résous des devinettes classiques.",
         play=play_devinettes, aliases=["devinette"], duration="1 min"),
    Game(name="charades", title="Charades", category="Devinettes",
         description="Trouve le mot à partir des indices 'mon premier, mon second'.",
         play=play_charades, aliases=["charade"], duration="1-2 min"),
    Game(name="enigmes", title="Énigmes", category="Devinettes",
         description="Résous des énigmes logiques.",
         play=play_enigmes, aliases=["enigme", "logique"], duration="1-2 min"),
]

for g in _riddle_games:
    game_registry.register(g)
