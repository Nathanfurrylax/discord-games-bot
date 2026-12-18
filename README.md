<p align="center">
  <img src=".github/assets/banner.svg" alt="Discord Games Bot" width="100%" />
</p>

<p align="center">
  <a href="#-fonctionnalités"><img src="https://img.shields.io/badge/Fonctionnalités-Explore-5865F2?style=for-the-badge&logo=discord&logoColor=white"></a>
  <a href="#-le-catalogue"><img src="https://img.shields.io/badge/Catalogue-102%20jeux-9B59B6?style=for-the-badge&logo=gamepad&logoColor=white"></a>
  <a href="#-démarrage-rapide"><img src="https://img.shields.io/badge/Démarrage-Rapide-43B581?style=for-the-badge&logo=rocket&logoColor=white"></a>
  <a href="#-installation-détaillée"><img src="https://img.shields.io/badge/Installation-Pas%20à%20pas-EB459E?style=for-the-badge&logo=wrench&logoColor=white"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/discord.py-2.3-5865F2?style=flat-square&logo=discord&logoColor=white">
  <img src="https://img.shields.io/badge/Jeux-102-ff6b6b?style=flat-square">
  <img src="https://img.shields.io/badge/Licence-MIT-green?style=flat-square">
  <img src="https://img.shields.io/badge/Maintenu-Oui-brightgreen?style=flat-square">
</p>

---

## ✨ Fonctionnalités

| 🎮 Jeux contre le bot | 🧩 Mots & devinettes | 📊 Quiz de culture |
|---|---|---|
| Morpion, Puissance 4, Gomoku, Yams, Blackjack, Mastermind, Pendu, Bataille navale, Simon… | Anagrammes, Petit bac, Charades, Énigmes, Shiritori, Tabou, Palindromes… | Histoire, Géographie, Sciences, Musique, Cinéma, Sport, Tech, Espace, Mythologie… |

| ⚡ Réflexe & Mémoire | 🎉 Fête & social | ⌨️ Contrôle |
|---|---|---|
| Réaction, Simon, Vitesse de frappe, Séquences, Paires mémoire… | Would You Rather, Vérité/action, 20 questions, Sherlock, Aventure… | Commandes texte `!` + commandes slash `/` |

> 🎯 Une commande **`/help`** affiche un embed avec des commandes **cliquables et bleues**.

---

## 🏗️ Le catalogue

<p align="center"><img src=".github/assets/featured.svg" alt="Jeux vedettes" width="100%" /></p>

| Catégorie | Nombre | Exemples |
|---|---|---|
| 📚 **Quiz** | 25 | `quiz_culture`, `quiz_geo`, `quiz_histoire`, `quiz_musique`, `quiz_cinema` |
| ✍️ **Mots** | 17 | `pendu`, `anagrammes`, `petit_bac`, `shiritori`, `tabou`, `palindrome` |
| 🎲 **Dés** | 10 | `yam`, `421`, `poker_des`, `crape`, `menteur_des`, `grand_petit` |
| 🎰 **Ambiance** | 9 | `pierre_feuille_ciseaux`, `roulette`, `machine_a_sous`, `boule_magique`, `horoscope` |
| 🔢 **Maths** | 9 | `calcul_mental`, `suite_logique`, `operations_rapides`, `est_premier`, `multiple` |
| 🎭 **Fête** | 8 | `would_you_rather`, `verite_ou_action`, `20_questions`, `sherlock`, `aventure` |
| 🤔 **Devinettes** | 7 | `mastermind`, `plus_moins`, `nombre_mystere`, `juste_prix`, `enigmes` |
| 🃏 **Cartes** | 6 | `blackjack`, `bataille_cartes`, `sirocco`, `trente_et_un`, `carte_cachee` |
| ⚡ **Réflexe** | 6 | `simon`, `test_reflexe`, `vitesse_frappe`, `sequence_memoire` |
| 🕹️ **Plateau** | 5 | `tictactoe`, `puissance4`, `gomoku`, `allumettes`, `bataille_navale` |

> **Total : 102 jeux** — chacun jouable seul contre le bot.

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

# 3. Configurez votre token
cp .env.example .env
# ... éditez .env et collez votre token ...

# 4. Lancez le bot
python main.py
```

---

## 🛠️ Installation détaillée

<details>
<summary><b>🖱️ Cliquez pour déplier l'installation complète</b></summary>
<br>

### Prérequis
- Python 3.9+
- Un compte [Discord Developer](https://discord.com/developers/applications)

### Créer l'application
1. Rendez-vous sur le [Discord Developer Portal](https://discord.com/developers/applications).
2. Cliquez sur **New Application**, donnez un nom, puis créez-la.
3. Onglet **Bot** → **Add Bot** → **Reset Token** pour obtenir le token (⚠️ secret).
4. Activer les **Privileged Gateway Intents** nécessaires (Message Content, etc.).

### Inviter le bot
1. Onglet **OAuth2 → URL Generator**.
2. Cochez `bot` et `applications.commands`.
3. Permissions : Envoyer des messages, Lire l'historique, Ajouter des réactions.
4. Ouvrez l'URL générée et choisissez votre serveur.

### Configurer le token
```env
DISCORD_TOKEN=votre_token_de_bot_ici
PREFIX=!
GUILD_ID=
```
</details>

---

## ⌨️ Utilisation

| Commande | Description |
|----------|-------------|
| `/help` | Aide avec commandes cliquables |
| `/games` | Liste tous les jeux |
| `/play <jeu>` | Lance un jeu |
| `!help` | Aide des commandes texte |
| `!games` | Catalogue complet |
| `!play <jeu>` | Lance un jeu (texte) |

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

La commande `/help` affiche un **embed** récapitulatif. Elle met en avant des
**commandes slash cliquables** : elles apparaissent en **bleu**, et lorsqu'on
clique dessus, elles s'insèrent automatiquement dans la barre de chat.

```text
</commande:ID_de_la_commande>
```

Le bot récupère les IDs via `tree.fetch_commands()` au démarrage, puis génère ces
références. Tant que les IDs ne sont pas chargés, un repli en texte simple est affiché.

> 💡 Après le démarrage, laissez 2-3 s au bot pour synchroniser, puis `/help`.

---

## 🗂️ Structure du projet

```
discord-games-bot/
├── main.py                  # Point d'entrée
├── requirements.txt         # Dépendances
├── .env.example             # Modèle de configuration
├── .github/assets/          # Bannières & assets SVG animés
├── bot/
│   ├── client.py            # Client Discord + cog central (help, jeux)
│   └── __init__.py
└── games/
    ├── base.py  ├── registry.py  ├── loader.py  └── utils.py
    ├── board_games.py  dice_games.py  card_games.py  word_games.py
    ├── guessing_games.py  quiz_games.py  quiz_games_extra.py  party_games.py
    ├── riddle_games.py  math_games.py  utility_games.py  reaction_games.py
    ├── extra_games.py  classic_games.py  more_games.py  final_games.py
```

---

## ➕ Ajouter un jeu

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

Ajoutez l'import dans `games/loader.py`, redémarrez, et votre jeu apparaît dans `/games`.

---

## ⚙️ Personnalisation

- **Préfixe** : modifiez `PREFIX` dans `.env` (défaut `!`).
- **Commandes slash** : synchronisation automatique au démarrage.
- **Couleurs/embeds** : personnalisez les helpers dans `games/base.py` et `games/utils.py`.
- **Assets animés** : les fichiers `.github/assets/*.svg` sont entièrement personnalisables.

---

## ❓ FAQ

<details>
<summary><b>Pourquoi les commandes de `/help` ne sont pas cliquables ?</b></summary>
Le bot doit d'abord récupérer les IDs de ses commandes après synchronisation.
Relancez `/help` quelques secondes après le démarrage. Vérifiez aussi que
`applications.commands` a bien été coché lors de l'invitation.
</details>

<details>
<summary><b>Comment ajouter mes propres questions de quiz ?</b></summary>
Ajoutez des entrées à `QUIZ_BANK` dans `games/quiz_games.py`
ou `EXTRA_QUIZ` dans `games/quiz_games_extra.py`.
</details>

<details>
<summary><b>Le bot ne répond pas aux jeux ?</b></summary>
Vérifiez les permissions *Envoyer des messages* et *Ajouter des réactions*
sur le salon utilisé.
</details>

---

## 🐛 Dépannage

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError: No module named 'discord'` | `pip install -r requirements.txt` |
| `DISCORD_TOKEN` manquant | Vérifiez `.env` |
| Commandes `/` absentes | Ré-invitez avec `applications.commands`, attendez |
| Le bot ne répond pas | Permissions messages + réactions |

---

## 📄 Licence

MIT © 2026 — Projet libre, modifiez et partagez sans restriction.
