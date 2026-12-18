# 🎮 Discord Games Bot — 102 mini-jeux

Un bot Discord en Python (`discord.py`) embarquant **102 jeux** jouables en chat :
morpion, Mastermind, Yams (Yahtzee), pendu, blackjack, quiz, bataille navale,
Simon, et bien plus encore.

---

## ✨ Fonctionnalités

- 🕹️ **102 jeux** répartis en 11 catégories (Plateau, Dés, Cartes, Mots,
  Devinettes, Quiz, Maths, Réflexe, Fête, Ambiance, etc.)
- 🧠 **Jeux contre le bot** : morpion, puissance 4, gomoku, yams, blackjack,
  maître de, pendu, bataille navale, Simon...
- 🧩 **Jeux de mots & devinettes** : anagrammes, petit bac, charades, énigmes, shiritori...
- 📊 **25 quiz de culture générale** (histoire, géo, sciences, musique, ciné, sport, tech...)
- ⚡ **Jeux de réflexe** : test de réaction, mémoire, vitesse de frappe, séquences
- 🎉 **Jeux de fête** : Would You Rather, vérité ou action, 20 questions, Sherlock...
- ⌨️ **Commandes texte** (`!play`, `!games`) **et commandes slash** (`/play`, `/games`)
- 🔌 Architecture modulaire : chaque jeu est un objet `Game` ajouté à un registre.

---

## 📦 Installation

### Prérequis
- Python 3.9+
- Un compte [Discord Developer](https://discord.com/developers/applications)

### Étapes

1. **Cloner / copier le projet** :
   ```bash
   git clone <url-du-depot>
   cd discord-games-bot
   ```

2. **Créer l'environnement virtuel** (recommandé) :
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows : .venv\Scripts\activate
   ```

3. **Installer les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer le token** :
   - Copiez `.env.example` vers `.env` :
     ```bash
     cp .env.example .env
     ```
   - Ouvrez [Discord Developer Portal](https://discord.com/developers/applications)
   - Créez une application → onglet **Bot** → **Reset Token** → copiez le token
   - Collez-le dans `.env` : `DISCORD_TOKEN=votre_token`

5. **Inviter le bot sur votre serveur** :
   - Dans le portail, onglet **OAuth2 → URL Generator**
   - Cochez `bot` et `applications.commands`
   - Sélectionnez les permissions (envoyer des messages, lire l'historique, ajouter des réactions)
   - Ouvrez l'URL générée et choisissez votre serveur

6. **Lancer le bot** :
   ```bash
   python main.py
   ```

---

## 🚀 Utilisation

| Commande | Description |
|----------|-------------|
| `!games` ou `/games` | Liste tous les jeux disponibles |
| `!play <jeu>` ou `/play <jeu>` | Lance un jeu (ex : `!play tictactoe`) |
| `!play help` | Aide rapide |

### Exemples
```
!play tictactoe      → Māorpion contre le bot
!play mastermind      → Retrouve la combinaison de couleurs
!play yam             → Yams / Yahtzee contre le bot
!play pendu           → Devine le mot caché
!play blackjack       → 21 contre le croupier
!play quiz_france     → 5 questions sur la France
!play simon           → Répète la séquence de couleurs
```

---

## 🗂️ Structure du projet

```
discord-games-bot/
├── main.py                  # Point d'entrée
├── requirements.txt         # Dépendances
├── .env.example             # Modèle de configuration
├── bot/
│   ├── client.py            # Client Discord + cog central (dispatch des jeux)
│   └── __init__.py
└── games/
    ├── base.py              # Classe `Game` + helpers
    ├── registry.py          # Registre global des jeux
    ├── loader.py            # Charge tous les modules de jeux
    ├── utils.py             # Helpers d'interaction (réactions, temps, etc.)
    ├── board_games.py       # Morpion, puissance 4, gomoku, allumettes, bataille navale
    ├── dice_games.py        # Yams, 421, poker aux dés, crape...
    ├── card_games.py        # Blackjack, bataille, sirocco...
    ├── word_games.py        # Pendu, anagrammes, petit bac, shiritori...
    ├── guessing_games.py    # Mastermind, plus/moins, nombre mystère, juste prix
    ├── quiz_games.py        # Quiz à choix multiples (data-driven)
    ├── quiz_games_extra.py  # Quiz supplémentaires (tech, cuisine, nature...)
    ├── party_games.py       # Would You Rather, vrai/faux, 20 questions...
    ├── riddle_games.py      # Devinettes, charades, énigmes
    ├── math_games.py        # Calcul mental, suites, opérations rapides
    ├── utility_games.py     # Pile ou face, roulette, machine à sous...
    ├── reaction_games.py    # Réaction, Simon, vitesse de frappe, mémoire...
    ├── extra_games.py       # Tabou, associations, palindromes...
    ├── classic_games.py     # Jeux classiques (cartes, dés, logique...)
    ├── more_games.py        # Mémoire, suites, mini-aventure...
    └── final_games.py       # Jeux finaux (alphabet, countdown, Sherlock...)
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
3. Redémarrez le bot : votre jeu apparaît dans `!games` et est jouable via `!play multiplication`.

---

## 🛠️ Personnalisation

- **Préfixe** : changez `PREFIX` dans `.env` (défaut `!`).
- **Commandes slash** : elles se synchronisent automatiquement au démarrage.
- **Couleurs/embeds** : personnalisez les helpers dans `games/base.py` et `games/utils.py`.

---

## 📄 Licence

Projet libre — utilisez, modifiez et partagez sans restriction.
