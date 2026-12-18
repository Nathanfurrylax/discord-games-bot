"""Jeux d'utilité et d'ambiance : pile ou face, roulette, pierre-feuille-ciseaux..."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# ---------------------------------------------------------------------------
# PIERRE-FEUILLE-CISEAUX
# ---------------------------------------------------------------------------

RPS = {"pierre": "rock", "feuille": "paper", "ciseaux": "scissors", "ciseau": "scissors"}
RPS_EMOJI = {"pierre": "🪨", "feuille": "📄", "ciseaux": "✂️"}
RPS_BEATS = {"pierre": "ciseaux", "feuille": "pierre", "ciseaux": "feuille"}


async def play_pfc(ctx):
    await ctx.send("🪨📄✂️ **Pierre-Feuille-Ciseaux**\nEnvoie `pierre`, `feuille` ou `ciseaux`.")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    choice = m.content.strip().lower()
    if choice not in RPS:
        return await ctx.send("❌ Envoie `pierre`, `feuille` ou `ciseaux`.")
    bot = random.choice(list(RPS.keys()))
    await ctx.send(f"Toi : {RPS_EMOJI[choice]} vs Moi : {RPS_EMOJI[bot]}")
    if choice == bot:
        await ctx.send("🤝 Égalité !")
    elif RPS_BEATS[choice] == bot:
        await ctx.send("🏆 Tu gagnes !")
    else:
        await ctx.send("🤖 Je gagne !")


async def play_pile_ou_face(ctx):
    await ctx.send("🪙 **Pile ou face** ? Envoie `pile` ou `face`.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Temps écoulé.")
    bet = m.content.strip().lower()
    result = random.choice(["pile", "face"])
    await ctx.send(f"🪙 La pièce retombe sur **{result}** !")
    if bet in ("pile", "face"):
        if bet == result:
            await ctx.send("🎉 Tu as vu juste !")
        else:
            await ctx.send("😅 Raté !")
    else:
        await ctx.send("❌ Envoie `pile` ou `face`.")


async def play_lance_des(ctx):
    n = random.randint(1, 6)
    await ctx.send(f"🎲 Le dé s'arrête sur **{n}** !")
    if n == 6:
        await ctx.send("🔥 Six parfait !")
    elif n == 1:
        await ctx.send("😔 Un... dommage.")


async def play_roulette(ctx):
    number = random.randint(0, 36)
    color = "rouge" if number in {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36} else \
            ("noir" if number != 0 else "vert")
    await ctx.send(f"🎡 La roulette s'arrête sur **{number} {color}** !")
    await ctx.send("Envoie `pair`, `impair`, `rouge`, `noir` ou un chiffre pour parier.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return
    bet = m.content.strip().lower()
    won = False
    if bet == "pair" and number % 2 == 0 and number != 0:
        won = True
    elif bet == "impair" and number % 2 == 1:
        won = True
    elif bet == "rouge" and color == "rouge":
        won = True
    elif bet == "noir" and color == "noir":
        won = True
    elif bet.isdigit() and int(bet) == number:
        won = True
    if won:
        await ctx.send("🏆 Tu gagnes ton pari !")
    elif bet in ("pair", "impair", "rouge", "noir") or bet.isdigit():
        await ctx.send("😔 Perdu, la maison gagne.")
    else:
        await ctx.send("❌ Mise invalide.")


async def play_machine_sous(ctx):
    symbols = ["🍒", "🍋", "🍊", "🔔", "💎", "7️⃣"]
    reels = [random.choice(symbols) for _ in range(3)]
    await ctx.send(f"🎰 **Machine à sous**\n{' | '.join(reels)}")
    if len(set(reels)) == 1:
        await ctx.send("💥 **JACKPOT !** Triple gagnant !")
    elif len(set(reels)) == 2:
        await ctx.send("🎉 Deux symboles identiques, petit gain !")
    else:
        await ctx.send("😅 Rien cette fois. Retente ta chance !")


async def play_boule_magique(ctx):
    answers = [
        "Oui, sans hésitation.", "Non, certainement pas.", "Peut-être bien...",
        "Demande-moi plus tard.", "Les signes disent oui.", "Ne compte pas là-dessus.",
        "Absolument !", "Je préfère ne pas répondre.", "C'est très probable.",
        "Mes sources disent non.", "Ça semble être une excellente idée.",
        "Réfléchis encore un peu.", "C'est écrit dans les étoiles.",
        "Fais confiance à ton instinct.", "C'est peu probable.",
    ]
    await ctx.send("🔮 **Boule magique**\nPose ta question, je te répondrai. Envoie ta question.")
    m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Pas de question.")
    await ctx.send(f"🔮 Réponse : *{random.choice(answers)}*")


async def play_nombre_aleatoire(ctx):
    low = random.randint(1, 50)
    high = low + random.randint(10, 200)
    await ctx.send(
        f"🔢 **Nombre aléatoire**\nEnvoie une plage, ex : `1 100` (deux nombres).\n"
        f"Astuce : par défaut, je choisis entre {low} et {high}."
    )
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    a, b = low, high
    if m:
        try:
            parts = m.content.split()
            a = int(parts[0]); b = int(parts[1])
        except (ValueError, IndexError):
            a, b = low, high
    if a > b:
        a, b = b, a
    await ctx.send(f"🎲 Nombre tiré : **{random.randint(a, b)}** (entre {a} et {b}).")


async def play_horoscope(ctx):
    signs = ["Bélier", "Taureau", "Gémeaux", "Cancer", "Lion", "Vierge",
             "Balance", "Scorpion", "Sagittaire", "Capricorne", "Verseau", "Poissons"]
    await ctx.send("⭐ **Horoscope**\nQuel est ton signe ? Envoie-le.")
    m = await utils.wait_text(ctx, timeout=30, allowed=[ctx.author.id])
    if m is None:
        return await ctx.send("⏱️ Pas de signe.")
    sign_input = m.content.strip().lower()
    sign = next((s for s in signs if s.lower() in sign_input), "un signe envoûtant")
    fortunes = [
        "Les étoiles te réservent une belle surprise aujourd'hui.",
        "Sois audacieux, une opportunité frappe à ta porte.",
        "Une rencontre marquante approche.",
        "Prends du temps pour toi, l'énergie est en ta faveur.",
        "Un projet démarrera bien. Persévère.",
        "Une décision importante se profile. Fais confiance à ton instinct.",
        "La chance sourit aux audacieux aujourd'hui.",
        "Méfie-toi des voyages improvisés... ou pas !",
    ]
    await ctx.send(f"♈ **{sign.capitalize()}** : {random.choice(fortunes)}")


_utility_games = [
    Game(name="pierre_feuille_ciseaux", title="Pierre-Feuille-Ciseaux", category="Ambiance",
         description="Joue au PFC contre le bot.",
         play=play_pfc, aliases=["pfc", "chifoumi", "pierrefeuilleciseaux"], duration="30 s"),
    Game(name="pile_ou_face", title="Pile ou Face", category="Ambiance",
         description="Parie pile ou face avec le bot.",
         play=play_pile_ou_face, aliases=["pile_face", "coinflip"], duration="30 s"),
    Game(name="lance_des", title="Lancer de dé", category="Ambiance",
         description="Lance un dé à 6 faces.",
         play=play_lance_des, aliases=["de", "roll_dice"], duration="10 s"),
    Game(name="roulette", title="Roulette", category="Ambiance",
         description="Parie sur la roulette de casino virtuelle.",
         play=play_roulette, aliases=["roulette_casino"], duration="1 min"),
    Game(name="machine_a_sous", title="Machine à sous", category="Ambiance",
         description="Tente le jackpot à la machine à sous.",
         play=play_machine_sous, aliases=["slot", "bandit_manchot"], duration="30 s"),
    Game(name="boule_magique", title="Boule magique", category="Ambiance",
         description="Pose une question, reçois une réponse mystique.",
         play=play_boule_magique, aliases=["magic8", "8ball"], duration="30 s"),
    Game(name="nombre_aleatoire", title="Nombre aléatoire", category="Ambiance",
         description="Tire un nombre aléatoire dans une plage.",
         play=play_nombre_aleatoire, aliases=["random_number", "aleatoire"], duration="30 s"),
    Game(name="horoscope", title="Horoscope", category="Ambiance",
         description="Reçois ta prédiction du jour.",
         play=play_horoscope, aliases=["astro"], duration="30 s"),
]

for g in _utility_games:
    game_registry.register(g)
