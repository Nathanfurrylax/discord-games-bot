"""Jeux de fête / conversations : Would You Rather, Vrai/Faux, 20 questions..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

WOULD_YOU_RATHER = [
    ("Perdre l'ouïe", "Perdre la vue"),
    ("Ne plus jamais manger de chocolat", "Ne plus jamais regarder de films"),
    ("Être célèbre pour toujours", "Être riche pour toujours"),
    ("Vivre dans l'espace", "Vivre sous l'océan"),
    ("Pouvoir voler", "Pouvoir être invisible"),
    ("Avoir un chat géant", "Avoir un chien géant"),
    ("Ne manger que des pizzas", "Ne manger que des sushis"),
    ("Revivre une journée de ton enfance", "Voir l'avenir"),
    ("Être toujours en retard", "Toujours arriver trop tôt"),
    ("Avoir le super pouvoir de lire dans les pensées", "Parler toutes les langues"),
    ("Vivre dans un monde sans internet", "Vivre dans un monde sans électricité"),
    ("Perdre tous tes cheveux", "Perdre tous tes dents"),
    ("Pouvoir remonter le temps", "Pouvoir arrêter le temps"),
    ("Être un héros de dessin animé", "Être un super-héros de film"),
    ("Manger des aliments sans goût", "Entendre sans arrêt une chanson"),
]

TRUE_OR_FALSE = [
    ("Un animal peut être gaucher.", True),
    ("L'eau bout plus vite en altitude.", True),
    ("Le miel ne se périme jamais.", True),
    ("La Terre est le plus grand objet du système solaire.", False),
    ("Les flamants roses naissent roses.", False),
    ("Une journée sur Vénus dure plus longtemps qu'une année sur Vénus.", True),
    ("Les oignons font pleurer à cause d'un gaz.", True),
    ("Les chauves-souris sont aveugles.", False),
    ("Les pingouins peuvent voler.", False),
    ("Eiffel a construit la Tour Eiffel pour l'expo universelle de 1889.", True),
    ("Les poissons rouges n'ont que 3 secondes de mémoire.", False),
    ("Le verre est un liquide à très haute viscosité.", False),
    ("Un groupe de flamants roses s'appelle un 'flamboiement'.", True),
    ("Les araignées ont 6 pattes.", False),
    ("Le lait contient du calcium.", True),
]

TWENTY_QUESTIONS_SUBJECTS = [
    "un éléphant", "un vélo", "un ordinateur", "une pizza", "la Tour Eiffel",
    "un livre", "une guitare", "un avion", "un pingouin", "un smartphone",
    "une montagne", "une horloge", "un ballon de foot", "une lampe",
    "un bateau", "un arbre", "une voiture", "un chien", "un ballon",
    "une piscine", "un train", "un parapluie", "une guitare électrique",
]


async def play_would_you_rather(ctx):
    a, b = random.choice(WOULD_YOU_RATHER)
    await ctx.send(
        f"🤔 **Would You Rather**\n"
        f"1️⃣ {a}\n2️⃣ {b}\n"
        "Réagis avec le numéro de ton choix, ou envoie `1` ou `2`."
    )
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        await ctx.send("⏱️ Pas de réponse. Chacun ses goûts !")
    else:
        await ctx.send("D'accord, choix noté ! Bon courage pour le dire aux autres 😄")


async def play_vrai_faux(ctx):
    statement, truth = random.choice(TRUE_OR_FALSE)
    await ctx.send(
        f"❓ **Vrai ou Faux**\n« {statement} »\n"
        "Envoie `vrai` ou `faux`."
    )
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip().lower() in ("vrai", "true", "v", "1"):
        user = True
    elif m.content.strip().lower() in ("faux", "false", "f", "0"):
        user = False
    else:
        return await ctx.send("❌ Envoie `vrai` ou `faux`.")
    if user == truth:
        await ctx.send("✅ Bonne réponse !")
    else:
        await ctx.send(f"❌ Raté ! C'était {('vrai' if truth else 'faux')}.")


async def play_20_questions(ctx):
    subject = random.choice(TWENTY_QUESTIONS_SUBJECTS)
    await ctx.send(
        f"❓ **20 Questions**\nJ'ai choisi **{subject}** (en secret).\n"
        "Pose des questions oui/non pour le deviner. Envoie `devinette <mot>` pour "
        "essayer de deviner, sinon pose ta question."
    )
    questions = 0
    while questions < 20:
        m = await utils.wait_text(ctx, timeout=60, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        if m.content.strip().lower().startswith("devinette"):
            if m.content.split(maxsplit=1)[1].strip().lower() in subject:
                return await ctx.send("🎉 **Bien joué, c'était bien ça !**")
            else:
                await ctx.send(f"❌ Non, ce n'est pas ça. C'était **{subject}**. Fin de partie.")
                return
        # réponse oui/non simulée
        answer = random.choice(["Oui", "Non"])
        questions += 1
        await ctx.send(f"🤖 {answer}. (Question {questions}/20)")
    await ctx.send(f"🛑 20 questions écoulées ! C'était **{subject}**.")


async def play_verite_ou_action(ctx):
    truths = [
        "Quelle est ta plus grande peur ?",
        "Quelle est ta plus grande fierté ?",
        "As-tu déjà menti à un proche ?",
        "Quel est ton pire souvenir de vacances ?",
        "Quel est ton rêve le plus fou ?",
        "Qui est la personne que tu admires le plus ?",
        "Quelle est la chose la plus embarrassante que tu aies faite ?",
        "As-tu déjà eu un coup de foudre ?",
        "Quel est ton plat préféré ?",
    ]
    actions = [
        "Fais 10 pompes maintenant !",
        "Chante une chanson en voix de fausset.",
        "Imite un animal pendant 10 secondes.",
        "Parle en accent anglais pendant une minute.",
        "Envoie un emoji à la première personne de tes contacts.",
        "Danse pendant 15 secondes.",
        "Raconte une blague ratée.",
        "Fais le tour de la pièce comme un robot.",
    ]
    await ctx.send("🎭 **Vérité ou Action** ? Réponds `verite` ou `action`.")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    if m.content.strip().lower() in ("verite", "vérité", "vrai"):
        await ctx.send(f"🤫 **Vérité** : {random.choice(truths)}")
    elif m.content.strip().lower() in ("action", "act"):
        await ctx.send(f"💃 **Action** : {random.choice(actions)}")
    else:
        await ctx.send("❌ Envoie `verite` ou `action`.")


async def play_emoji_devine(ctx):
    emoji_riddles = [
        ("🦁👑", "Le roi des animaux (lion)"),
        ("🌊🦈", "Le prédateur des océans (requin)"),
        ("🍕🧀", "La spécialité italienne (pizza)"),
        ("🎸🎤", "Le groupe de rock en concert"),
        ("🥶❄️", "L'hiver"),
        ("☀️🌵", "Le désert chaud"),
        ("⚽🥅", "Le football"),
        ("🚗🏁", "La course automobile"),
        ("📚🏫", "L'école"),
        ("💻⌨️", "L'ordinateur"),
        ("🏰🛡️", "L'ère médiévale"),
        ("🍎🥧", "La tarte aux pommes"),
        ("🌙🌃", "La nuit"),
        ("🐝🍯", "Le miel"),
        ("🚀🌌", "L'univers / l'espace"),
    ]
    emoji, answer = random.choice(emoji_riddles)
    await ctx.send(f"🧩 **Émoji devine**\nQu'est-ce que ces émojis représentent ? {emoji}\nEnvoie ta réponse.")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send(f"⏱️ Temps écoulé. La réponse était : {answer}.")
    if m.content.strip().lower() in answer.lower() or answer.split(" (")[0].lower() in m.content.lower():
        await ctx.send(f"✅ Bonne réponse : {answer} !")
    else:
        await ctx.send(f"❌ La réponse était : {answer}.")


_party_games = [
    Game(name="would_you_rather", title="Would You Rather", category="Fête",
         description="Choisis entre deux dilemmes impossibles.",
         play=play_would_you_rather, aliases=["wyr", "tu_prefererais"], duration="1 min"),
    Game(name="vrai_faux", title="Vrai ou Faux", category="Fête",
         description="Trouve si une affirmation est vraie ou fausse.",
         play=play_vrai_faux, aliases=["vraifaux", "truefalse"], duration="1 min"),
    Game(name="20_questions", title="20 Questions", category="Fête",
         description="Devine ce que le bot a choisi en posant jusqu'à 20 questions.",
         play=play_20_questions, aliases=["20questions", "20q"], duration="3-4 min"),
    Game(name="verite_ou_action", title="Vérité ou Action", category="Fête",
         description="Joue à vérité ou action avec le bot.",
         play=play_verite_ou_action, aliases=["verite", "action", "v_action"], duration="1 min"),
    Game(name="emoji_devine", title="Émoji devine", category="Fête",
         description="Devine ce que représentent des émojis.",
         play=play_emoji_devine, aliases=["emoji", "emojidevine"], duration="1 min"),
]

for g in _party_games:
    game_registry.register(g)
