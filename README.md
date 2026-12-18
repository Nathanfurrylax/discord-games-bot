<div align="center">

# 🎮 Discord Games Bot

### 102 mini-jeux jouables dans votre salon Discord

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![discord.py](https://img.shields.io/badge/discord.py-2.3-5865F2?logo=discord&logoColor=white)](https://discordpy.readthedocs.io/)
[![Licence](https://img.shields.io/badge/Licence-MIT-green.svg)](LICENSE)
[![Jeux](https://img.shields.io/badge/Jeux-102-ff6b6b)](#-le-catalogue)
[![Statut](https://img.shields.io/badge/Statut-actif-brightgreen)](#-installation)

**Morpion · Mastermind · Yams · Pendu · Blackjack · Quiz · Bataille navale · Simon…**

</div>

---

## 📖 Sommaire

- [✨ Fonctionnalités](#-fonctionnalités)
- [🏗️ Le catalogue](#-le-catalogue)
- [🚀 Démarrage rapide](#-démarrage-rapide)
- [🛠️ Installation détaillée](#-installation-détaillée)
- [⌨️ Utilisation](#️-utilisation)
- [🧭 La commande /help](#-la-commande-help)
- [🗂️ Structure du projet](#️-structure-du-projet)
- [➕ Ajouter un jeu](#-ajouter-un-jeu)
- [⚙️ Personnalisation](#️-personnalisation)
- [❓ FAQ](#-faq)
- [🐛 Dépannage](#-dépannage)
- [📄 Licence](#-licence)

---

## ✨ Fonctionnalités

- 🕹️ **102 jeux** répartis en **11 catégories** (Plateau, Dés, Cartes, Mots,
  Devinettes, Quiz, Maths, Réflexe, Fête, Ambiance…).
- 🧠 **Jeux contre le bot** : morpion, puissance 4, gomoku, yams, blackjack,
  mastermind, pendu, bataille navale, Simon…
- 🧩 **Jeux de mots & devinettes** : anagrammes, petit bac, charades, énigmes, shiritori…
- 📊 **25 quiz de culture générale** : histoire, géographie, sciences, musique,
  cinéma, sport, technologie, food, espace, mythologie…
- ⚡ **Jeux de réflexe** : test de réaction, mémoire, vitesse de frappe, séquences.
- 🎉 **Jeux de fête** : Would You Rather, vérité ou action, 20 questions, Sherlock…
- ⌨️ **Commandes texte** (`!play`, `!games`) **et commandes slash** (`/play`, `/games`, `/help`).
- 🎯 **Commande `/help`** qui affiche un embed avec des commandes **cliquables et bleues**.
- 🔌 **Architecture modulaire** : chaque jeu est un objet `Game` ajouté à un registre.

---

## 🏗️ Le catalogue

| Catégorie | Nombre | Exemples de jeux |
|---|---|---|
| **Quiz** | 25 | `quiz_culture`, `quiz_geo`, `quiz_histoire`, `quiz_sciences`, `quiz_musique`, `quiz_cinema` |
| **Mots** | 17 | `pendu`, `anagrammes`, `petit_bac`, `shiritori`, `tabou`, `palindrome`, `mot_plus_long` |
| **Dés** | 10 | `yam`, `421`, `poker_des`, `crape`, `menteur_des`, `grand_petit`, `double_des` |
| **Ambiance** | 9 | `pierre_feuille_ciseaux`, `roulette`, `machine_a_sous`, `boule_magique`, `horoscope` |
| **Maths** | 9 | `calcul_mental`, `suite_logique`, `operations_rapides`, `est_premier`, `multiple` |
| **Fête** | 8 | `would_you_rather`, `verite_ou_action`, `20_questions`, `sherlock`, `aventure` |
| **Devinettes** | 7 | `mastermind`, `plus_moins`, `nombre_mystere`, `juste_prix`, `devinettes`, `enigmes` |
| **Cartes** | 6 | `blackjack`, `bataille_cartes`, `sirocco`, `trente_et_un`, `carte_cachee` |
| **Réflexe** | 6 | `simon`, `test_reflexe`, `vitesse_frappe`, `sequence_memoire`, `memoire_pair` |
| **Plateau** | 5 | `tictactoe`, `puissance4`, `gomoku`, `allumettes`, `bataille_navale` |

> **Total : 102 jeux.** Chaque jeu est jouable seul contre le bot.

---

## 🚀 Démarrage rapide

```bash
# 1. Clonez le dépôt
git clone <url-du-depot>
cd discord-games-bot

# 2. Environnement virtuel + dépendances
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configurez votre token (voir ci-dessous)
cp .env.example .env
# ... éditez .env et collez votre token ...

# 4. Lancez le bot
python main.py
```

---

## 🛠️ Installation détaillée

### Prérequis

- Python 3.9+
- Un compte [Discord Developer](https://discord.com/developers/applications)

### Créer l'application et le bot

1. Rendez-vous sur le [Discord Developer Portal](https://discord.com/developers/applications).
2. Cliquez sur **New Application**, donnez un nom, puis créez-la.
3. Dans l'onglet **Bot**, cliquez sur **Add Bot** puis **Reset Token**
   pour obtenir le token (⚠️ conservez-le secret).
4. Sous **Privileged Gateway Intents**, activez les intents requis
   (Message Content, Server Members, Presence) si votre usage les nécessite.

### Inviter le bot

1. Onglet **OAuth2 → URL Generator**.
2. Cochez `bot` et `applications.commands`.
3. Sélectionnez les permissions :
   - Envoyer des messages
   - Lire l'historique des messages
   - Ajouter des réactions
4. Ouvrez l'URL générée et choisissez votre serveur.

### Configurer le token

Copiez `.env.example` vers `.env` puis remplissez :

```env
DISCORD_TOKEN=votre_token_de_bot_ici
PREFIX=!
GUILD_ID=
```

---

## ⌨️ Utilisation

| Commande | Description |
|----------|-------------|
| `/help` | Affiche l'aide avec les commandes cliquables |
| `/games` | Liste tous les jeux disponibles |
| `/play <jeu>` | Lance un jeu (ex : `/play tictactoe`) |
| `!help` | Aide des commandes texte |
| `!games` | Catalogue complet des jeux |
| `!play <jeu>` | Lance un jeu en commande texte |

### Exemples

| Commande | Jeu |
|----------|-----|
| `/play tictactoe` | Morpion contre le bot |
| `/play mastermind` | Retrouve la combinaison de couleurs |
| `/play yam` | Yams / Yahtzee contre le bot |
| `/play pendu` | Devine le mot caché |
| `/play blackjack` | 21 contre le croupier |
| `/play quiz_france` | 5 questions sur la France |
| `/play simon` | Répète la séquence de couleurs |

---

## 🧭 La commande /help

La commande `/help` affiche un **embed** récapitulatif de l'aide. Elle met en
avant des **commandes slash cliquables** : celles-ci apparaissent en **bleu**
et, lorsqu'on clique dessus, s'insèrent automatiquement dans la barre de chat
(il suffit ensuite de compléter les arguments et d'appuyer sur Entrée).

### Comment ça marche techniquement ?

Pour rendre une commande cliquable, Discord utilise le format :

```
</commande:ID_de_la_commande>
```

Le bot récupère les IDs de ses commandes via `tree.fetch_commands()` au démarrage
(`setup_hook`), puis génère ces références. Tant que les IDs ne sont pas
disponibles (ex. avant la première synchro), l'embed affiche le repli en texte
simple `/play`, `/games`, etc.

> 💡 **À savoir** : après un démarrage, laissez un court instant au bot pour
> synchroniser ses commandes, puis `/help` affichera les versions cliquables.

---

## 🗂️ Structure du projet

```
discord-games-bot/
├── main.py                  # Point d'entrée
├── requirements.txt         # Dépendances
├── .env.example             # Modèle de configuration
├── bot/
│   ├── client.py            # Client Discord + cog central (help, jeux)
│   └── __init__.py
└── games/
    ├── base.py              # Classe `Game` + helpers
    ├── registry.py          # Registre global des jeux
    ├── loader.py            # Charge tous les modules de jeux
    ├── utils.py             # Helpers d'interaction (réactions, temps…)
    ├── board_games.py       # Morpion, puissance 4, gomoku, allumettes, bataille navale
    ├── dice_games.py        # Yams, 421, poker aux dés, crape…
    ├── card_games.py        # Blackjack, bataille, sirocco…
    ├── word_games.py        # Pendu, anagrammes, petit bac, shiritori…
    ├── guessing_games.py    # Mastermind, plus/moins, nombre mystère, juste prix
    ├── quiz_games.py        # Quiz à choix multiples (data-driven)
    ├── quiz_games_extra.py  # Quiz supplémentaires (tech, cuisine, nature…)
    ├── party_games.py       # Would You Rather, vrai/faux, 20 questions…
    ├── riddle_games.py      # Devinettes, charades, énigmes
    ├── math_games.py        # Calcul mental, suites, opérations rapides
    ├── utility_games.py     # Pile ou face, roulette, machine à sous…
    ├── reaction_games.py    # Réaction, Simon, vitesse de frappe, mémoire…
    ├── extra_games.py       # Tabou, associations, palindromes…
    ├── classic_games.py     # Jeux classiques (cartes, dés, logique…)
    ├── more_games.py        # Mémoire, suites, mini-aventure…
    └── final_games.py       # Jeux finaux (alphabet, countdown, Sherlock…)
```

---

## ➕ Ajouter un jeu

1. Créez un module `games/mon_jeu.py` :

   ```python
   from games.base import Game
   from games.registry import game_registry
   import games.utils as utils

   async def play_multiplication(ctx):
       await ctx.send("Combien font 7 × 8 ?")
       m = await utils.wait_text(ctx)
       if m and m.content.strip() == "56":
           await ctx.send("✅ Bravo !")
       else:
           await ctx.send("❌ C'était 56.")

   game_registry.register(Game(
       name="multiplication",
       title="Multiplication",
       category="Maths",
       description="Une petite multiplication à résoudre.",
       play=play_multiplication,
   ))
   ```

2. Ajoutez l'import dans `games/loader.py`.
3. Redémarrez le bot : votre jeu apparaît dans `/games` et `/play multiplication`.

---

## ⚙️ Personnalisation

- **Préfixe** : changez `PREFIX` dans `.env` (défaut `!`).
- **Commandes slash** : elles se synchronisent automatiquement au démarrage.
- **Couleurs / embeds** : personnalisez les helpers dans `games/base.py` et `games/utils.py`.
- **Icônes et emojis** : chaque jeu et catégorie peut être ajusté librement.

---

## ❓ FAQ

**Q : Pourquoi les commandes de `/help` ne sont pas cliquables (bleues) ?**
R : Le bot doit d'abord récupérer les IDs de ses commandes après synchronisation.
Relancez `/help` quelques secondes après le démarrage. Si le problème persiste,
vérifiez que `applications.commands` a bien été coché lors de l'invitation.

**Q : Un jeu ne répond pas, que faire ?**
R : Vérifiez que le bot dispose des permissions *Envoyer des messages* et
*Ajouter des réactions* sur le salon utilisé.

**Q : Comment changer la langue des jeux ?**
R : Les textes sont en français. Vous pouvez traduire les chaînes directement
dans les modules `games/*.py`.

**Q : Puis-je ajouter mes propres questions de quiz ?**
R : Oui ! Ajoutez des entrées à la banque `QUIZ_BANK` dans `games/quiz_games.py`
ou `EXTRA_QUIZ` dans `games/quiz_games_extra.py`.

---

## 🐛 Dépannage

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError: No module named 'discord'` | Installez `requirements.txt` : `pip install -r requirements.txt` |
| `DISCORD_TOKEN` manquant | Vérifiez que `.env` existe et contient le token |
| Le bot ne démarre pas | Lancez `python main.py` et regardez les logs |
| Les commandes `/` n'apparaissent pas | Ré-invitez le bot avec `applications.commands` et attendez quelques secondes |
| Le bot ne répond pas aux jeux | Accordez les permissions messages + réactions sur le salon |

---

## 📄 Licence

MIT © 2026 — Projet libre, utilisez, modifiez et partagez sans restriction.
