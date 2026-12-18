"""Quiz à choix multiples — plusieurs catégories, format data-driven.

Chaque catégorie de quiz devient un jeu enregistré dans le registre.
Chaque question est (question, [4 choix], indice_réponse). L'utilisateur
répond avec 1/2/3/4 (réaction) ou par le numéro.
"""

from __future__ import annotations

import random

import discord

import games.utils as utils
from games.base import Game
from games.registry import game_registry

# Format : (question, [a, b, c, d], indice_du_bon (0-3))
QUIZ_BANK = {
    "culture": [
        ("Quelle est la capitale de la France ?", ["Lyon", "Marseille", "Paris", "Nice"], 2),
        ("Combien de côtés a un hexagone ?", ["5", "6", "7", "8"], 1),
        ("Qui a peint la Joconde ?", ["Michel-Ange", "Raphaël", "Léonard de Vinci", "Van Gogh"], 2),
        ("Quel est le plus grand océan du monde ?", ["Atlantique", "Indien", "Arctique", "Pacifique"], 3),
        ("En quelle année a eu lieu la Révolution française ?", ["1776", "1789", "1799", "1815"], 1),
        ("Quel est le symbole chimique de l'or ?", ["Ag", "Au", "Fe", "O"], 1),
        ("Combien y a-t-il de planètes dans le système solaire ?", ["7", "8", "9", "10"], 1),
        ("Quel animal est le plus rapide sur terre ?", ["Lion", "Guépard", "Antilope", "Cheval"], 1),
        ("Quelle est la monnaie du Japon ?", ["Yuan", "Won", "Yen", "Bath"], 2),
        ("Qui a écrit 'Les Misérables' ?", ["Balzac", "Zola", "Victor Hugo", "Flaubert"], 2),
        ("Quel est le plus haut sommet du monde ?", ["K2", "Everest", "Mont Blanc", "Kilimandjaro"], 1),
        ("Combien de continents y a-t-il ?", ["5", "6", "7", "8"], 2),
        ("Quel instrument a 88 touches ?", ["Violon", "Guitare", "Piano", "Flûte"], 2),
        ("Quelle est la capitale de l'Australie ?", ["Sydney", "Melbourne", "Canberra", "Perth"], 2),
        ("Quel gaz les plantes absorbent-elles ?", ["Oxygène", "Azote", "Dioxyde de carbone", "Hélium"], 2),
    ],
    "geo": [
        ("Quel est le plus grand désert chaud ?", ["Gobi", "Sahara", "Kalahari", "L'Atacama"], 1),
        ("Quel fleuve traverse le Caire ?", ["Amazone", "Mississippi", "Nil", "Tigre"], 2),
        ("Quel pays a la plus grande superficie ?", ["Canada", "Chine", "Russie", "USA"], 2),
        ("Combien d'États comptent les USA ?", ["48", "49", "50", "51"], 2),
        ("Quel est le plus petit pays du monde ?", ["Monaco", "Vatican", "Saint-Marin", "Liechtenstein"], 1),
        ("Quel continent est le plus peuplé ?", ["Europe", "Afrique", "Asie", "Amérique du Sud"], 2),
        ("Quelle est la capitale de l'Italie ?", ["Milan", "Naples", "Rome", "Turin"], 2),
        ("Quel océan borde les côtes ouest de l'Afrique ?", ["Indien", "Atlantique", "Pacifique", "Arctique"], 1),
        ("Quel est le plus long fleuve du monde ?", ["Nil", "Amazone", "Yangtsé", "Mississippi"], 1),
        ("Quel pays est en forme de botte ?", ["Grèce", "Portugal", "Italie", "Espagne"], 2),
        ("Quelle est la capitale du Canada ?", ["Toronto", "Vancouver", "Ottawa", "Montréal"], 2),
        ("Quel est le point le plus bas de la Terre ?", ["Vallée de la mort", "Mer Morte", "Caspienne", "Fosse des Mariannes"], 1),
        ("Quel pays a pour capitale Buenos Aires ?", ["Brésil", "Argentine", "Chili", "Pérou"], 1),
        ("Où se trouve le mont Fuji ?", ["Chine", "Corée", "Japon", "Indonésie"], 2),
        ("Quelle est la capitale de l'Espagne ?", ["Barcelone", "Madrid", "Séville", "Valence"], 1),
    ],
    "sciences": [
        ("Quel est l'élément le plus abondant de l'Univers ?", ["Oxygène", "Carbone", "Hydrogène", "Hélium"], 2),
        ("Combien de planètes sont classées comme 'géantes gazeuses' ?", ["2", "3", "4", "5"], 2),
        ("Quelle est la vitesse de la lumière (approx.) ?", ["150 000 km/s", "300 000 km/s", "500 000 km/s", "1 million km/s"], 1),
        ("Quel est l'animal le plus lourd du monde ?", ["Éléphant", "Requin baleine", "Baleine bleue", "Calmar géant"], 2),
        ("Combien d'os possède un adulte humain ?", ["106", "156", "206", "256"], 2),
        ("Quelle est la planète la plus proche du Soleil ?", ["Vénus", "Terre", "Mars", "Mercure"], 3),
        ("Quel est le pH neutre ?", ["5", "6", "7", "8"], 2),
        ("Quelle est la substance la plus dure de notre corps ?", ["Fer", "Os", "Émail dentaire", "Calcium"], 2),
        ("Combien de chromosomes possède un humain ?", ["23", "44", "46", "48"], 2),
        ("Quel est le plus grand organe du corps humain ?", ["Cerveau", "Foie", "Peau", "Cœur"], 2),
        ("Quelle planète est surnommée 'la planète rouge' ?", ["Vénus", "Jupiter", "Mars", "Pluton"], 2),
        ("Quelle est l'unité de mesure de l'intensité du courant ?", ["Volt", "Ohm", "Ampère", "Watt"], 2),
        ("Quel gaz compose environ 78% de l'atmosphère ?", ["Oxygène", "Argon", "Dioxyde de carbone", "Azote"], 3),
        ("Combien de pattes a une araignée ?", ["6", "8", "10", "12"], 1),
        ("Quelle est la température d'ébullition de l'eau ?", ["90°C", "100°C", "110°C", "120°C"], 1),
    ],
    "histoire": [
        ("En quelle année a commencé la Seconde Guerre mondiale ?", ["1936", "1939", "1941", "1945"], 1),
        ("Qui était le premier empereur romain ?", ["Jules César", "Auguste", "Néron", "Trajan"], 1),
        ("Quel mur est tombé en 1989 ?", ["Mur d'Hadrien", "Grande Muraille", "Mur de Berlin", "Mur des Lamentations"], 2),
        ("Qui a débarqué sur la Lune en 1969 ?", ["Buzz Aldrin", "Neil Armstrong", "Yuri Gagarine", "Michael Collins"], 1),
        ("En quelle année l'Union européenne s'est-elle formée avec le traité de Maastricht ?", ["1986", "1992", "1995", "2000"], 1),
        ("Qui était le pharaon de l'Égypte ancienne le plus célèbre ?", ["Ramsès II", "Toutânkhamon", "Cléopâtre", "Khéops"], 1),
        ("Quel empire était dirigé par Napoléon ?", ["Empire romain", "Empire byzantin", "Empire français", "Empire ottoman"], 2),
        ("En quelle année l'homme a-t-il marché sur la Lune pour la première fois ?", ["1965", "1967", "1969", "1971"], 2),
        ("Quelle civilisation a construit Machu Picchu ?", ["Aztèques", "Mayas", "Incas", "Olmèques"], 2),
        ("Qui a découvert l'Amérique en 1492 ?", ["Vasco de Gama", "Christophe Colomb", "Magellan", "Marco Polo"], 1),
        ("Quel conflit a opposé la Corée du Nord et du Sud dans les années 1950 ?", ["Guerre froide", "Guerre de Corée", "Guerre du Vietnam", "Guerre civile"], 1),
        ("Quelle était la capitale de l'Empire byzantin ?", ["Rome", "Athènes", "Constantinople", "Alexandrie"], 2),
        ("En quelle année s'est terminée la Première Guerre mondiale ?", ["1916", "1918", "1920", "1922"], 1),
        ("Qui a inventé l'imprimerie à caractères mobiles ?", ["Albert Einstein", "Galilée", "Johannes Gutenberg", "Thomas Edison"], 2),
        ("Quel traité a divisé l'Allemagne après 1945 ?", ["Traité de Versailles", "Accords de Yalta", "Traité de Vienne", "Traité de Rome"], 1),
    ],
    "musique": [
        ("Qui a chanté 'Bohemian Rhapsody' ?", ["The Beatles", "Queen", "Pink Floyd", "Rolling Stones"], 1),
        ("Quel est le nom du chanteur des Rolling Stones ?", ["Paul McCartney", "Mick Jagger", "Elvis", "Freddie Mercury"], 1),
        ("Quel instrument comporte 6 cordes ?", ["Violoncelle", "Harpe", "Guitare", "Alto"], 2),
        ("Qui est surnommé le 'King of Pop' ?", ["Prince", "Michael Jackson", "Justin Timberlake", "Bruno Mars"], 1),
        ("Quel groupe a sorti l'album 'Abbey Road' ?", ["The Who", "Deep Purple", "The Beatles", "AC/DC"], 2),
        ("Quelle est la note la plus grave d'un piano ?", ["Do", "La", "Fa", "Sol"], 0),
        ("En quelle année est mort Mozart ?", ["1756", "1766", "1776", "1791"], 3),
        ("Quel genre musical est associé à Elvis Presley ?", ["Jazz", "Rock 'n' roll", "Country", "Blues"], 1),
        ("Qui a composé la '9e symphonie' ?", ["Bach", "Mozart", "Beethoven", "Schubert"], 2),
        ("Quel instrument est souvent appelé 'le roi des instruments' ?", ["Violon", "Orgue", "Saxophone", "Piano"], 1),
        ("Quel groupe français a chanté 'Tomber la chemise' ?", ["Téléphone", "Indochine", "Zebda", "M83"], 2),
        ("Quelle chanteuse est connue pour 'La Vie en rose' ?", ["Dalida", "Édith Piaf", "France Gall", "Mireille Mathieu"], 1),
        ("Quel est l'instrument signature de Jimi Hendrix ?", ["Basse", "Batterie", "Guitare électrique", "Clavier"], 2),
        ("Combien de musiciens forment un trio ?", ["2", "3", "4", "5"], 1),
        ("Quel compositeur est devenu sourd ?", ["Mozart", "Chopin", "Beethoven", "Tchaïkovski"], 2),
    ],
    "cinema": [
        ("Qui a réalisé 'Titanic' ?", ["Steven Spielberg", "James Cameron", "Christopher Nolan", "Ridley Scott"], 1),
        ("Quel acteur joue Iron Man dans le MCU ?", ["Chris Evans", "Chris Hemsworth", "Robert Downey Jr.", "Mark Ruffalo"], 2),
        ("Quel film a gagné l'Oscar du meilleur film en 2020 ?", ["1917", "Once Upon a Time in Hollywood", "Parasite", "Joker"], 2),
        ("Quel est le nom du vaisseau dans 'Star Wars' ?", ["Enterprise", "Millennium Falcon", "Serenity", "Galactica"], 1),
        ("Qui réalise les films 'Inception' et 'Interstellar' ?", ["James Cameron", "Quentin Tarantino", "Christopher Nolan", "Denis Villeneuve"], 2),
        ("Quel acteur est surnommé 'The Rock' ?", ["John Cena", "Dwayne Johnson", "Vin Diesel", "Jason Statham"], 1),
        ("Dans quel film trouve-t-on le personnage d'ET ?", ["Close Encounters", "E.T.", "Fury", "Gremlins"], 1),
        ("Quelle est la princesse dans 'La Reine des neiges' ?", ["Cendrillon", "Raiponce", "Elsa", "Ariel"], 2),
        ("Qui a joué le Joker dans 'The Dark Knight' ?", ["Joaquin Phoenix", "Heath Ledger", "Jack Nicholson", "Jared Leto"], 1),
        ("En quelle année est sorti 'Jurassic Park' ?", ["1988", "1991", "1993", "1995"], 2),
        ("Quel studio a produit 'Toy Story' ?", ["DreamWorks", "Pixar", "Universal", "Disney"], 1),
        ("Combien de films composent la trilogie originale 'Star Wars' ?", ["2", "3", "4", "6"], 1),
        ("Qui incarne James Bond dans 'Skyfall' ?", ["Pierce Brosnan", "Sean Connery", "Daniel Craig", "Roger Moore"], 2),
        ("Quel film d'animation a pour héros un rat chef cuisinier ?", ["Shrek", "Ratatouille", "L'histoire de jouets", "Coco"], 1),
        ("Quelle est la réplique culte de 'Terminator' ?", ["Yippee-ki-yay", "Je reviendrai", "May the Force", "Say hello"], 1),
    ],
    "sports": [
        ("Combien de joueurs compte une équipe de football sur le terrain ?", ["9", "10", "11", "12"], 2),
        ("En combien de temps dure un match de football (réglementaire) ?", ["80 min", "90 min", "100 min", "120 min"], 1),
        ("Quel sport se joue avec un volant ?", ["Tennis", "Squash", "Badminton", "Padel"], 2),
        ("Quelle équipe a gagné plus de Coupes du monde de football ?", ["Allemagne", "Argentine", "Brésil", "Italie"], 2),
        ("Combien de joueurs par équipe au basketball ?", ["4", "5", "6", "7"], 1),
        ("Quel athlète a couru le 100m le plus vite (record monde) ?", ["Carl Lewis", "Usain Bolt", "Tyson Gay", "Asafa Powell"], 1),
        ("En quel sport Michael Jordan est-il une légende ?", ["Football", "Tennis", "Basketball", "Baseball"], 2),
        ("Combien de trous compte un parcours de golf ?", ["9", "12", "18", "24"], 2),
        ("Quel pays organise les Jeux olympiques d'été de 2024 ?", ["Japon", "France", "Royaume-Uni", "Italie"], 1),
        ("Au tennis, comment appelle-t-on un service gagnant ?", ["Smash", "Ace", "Let", "Volée"], 1),
        ("Combien de joueurs par équipe au rugby à XV ?", ["13", "14", "15", "16"], 2),
        ("Quel sport se joue avec un palet ?", ["Ski", "Patinage artistique", "Hockey sur glace", "Bobsleigh"], 2),
        ("Quelle est la distance d'un marathon ?", ["40 km", "42,195 km", "45 km", "50 km"], 1),
        ("Dans quel sport y a-t-il des 'gardeens' ?", ["Cricket", "Baseball", "Handball", "Volleyball"], 0),
        ("Combien de sets faut-il gagner pour gagner un match de tennis en Grand Chelem messieurs ?", ["2", "3", "4", "5"], 1),
    ],
    "animaux": [
        ("Quel est l'animal terrestre le plus rapide ?", ["Antilope", "Lion", "Guépard", "Pronghorn"], 2),
        ("Combien de cœurs possède un poulpe ?", ["Un", "Deux", "Trois", "Quatre"], 2),
        ("Quel animal dort debout ?", ["Chien", "Cheval", "Chat", "Vache"], 1),
        ("Quelle est la plus grande espèce de requin ?", ["Grand blanc", "Requin tigre", "Requin-baleine", "Requin-marteau"], 2),
        ("Combien de temps un paresseux dort-il par jour (jusqu'à) ?", ["8h", "12h", "15h", "20h"], 3),
        ("Quel oiseau ne peut pas voler ?", ["Pigeon", "Autruche", "Mouette", "Corbeau"], 1),
        ("Quel animal change de couleur pour se camoufler ?", ["Caméléon", "Grenouille", "Iguane", "Gecko"], 0),
        ("Quel est le plus grand mammifère ?", ["Éléphant d'Afrique", "Rorqual", "Baleine bleue", "Requin baleine"], 2),
        ("Combien de pattes a une fourmi ?", ["4", "6", "8", "10"], 1),
        ("Quel animal est le symbole de la Chine ?", ["Tigre", "Dragon", "Panda", "Singe"], 2),
        ("Quel est le seul mammifère capable de voler ?", ["Écureuil volant", "Chauve-souris", "Lémurien", "Colugo"], 1),
        ("Quel oiseau est réputé pour imiter les sons ?", ["Perroquet", "Corbeau", "Moineau", "Hibou"], 0),
        ("Quel animal a le cou le plus long ?", ["Autruche", "Girafe", "Lama", "Alpaga"], 1),
        ("Combien de dents possède un requin sur plusieurs vies ?", ["~100", "~1 000", "~10 000", "~50 000"], 2),
        ("Quel est le plus petit mammifère du monde ?", ["Souris", "Musaraigne-étrusque", "Hamster", "Colibri"], 1),
    ],
    "jeux_video": [
        ("Quel est le jeu le plus vendu de tous les temps ?", ["GTA V", "Tetris", "Minecraft", "Wii Sports"], 2),
        ("Dans quel jeu trouve-t-on un 'Creeper' ?", ["Fortnite", "Minecraft", "Roblox", "Terraria"], 1),
        ("Qui est Mario ?", ["Un magicien", "Un plombier", "Un médecin", "Un pilote"], 1),
        ("Quelle console a été fabriquée par Sony ?", ["Xbox", "Nintendo 64", "PlayStation", "Sega Genesis"], 2),
        ("Dans quel jeu navigue Link ?", ["Zelda", "Final Fantasy", "Super Mario", "Kingdom Hearts"], 0),
        ("Quelle est la mascotte de Nintendo ?", ["Sonic", "Pikachu", "Mario", "Kirby"], 2),
        ("Quel jeu a popularisé le 'battle royale' ?", ["Overwatch", "PlayerUnknown's Battlegrounds", "Minecraft", "League of Legends"], 1),
        ("Combien de pokémons y avait-il dans la première génération ?", ["100", "151", "200", "251"], 1),
        ("Quel est le nom du personnage principal de 'The Legend of Zelda' ?", ["Zelda", "Link", "Ganondorf", "Epona"], 1),
        ("Sur quelle plateforme joue-t-on à 'Call of Duty: Warzone' ?", ["PC", "Consoles", "Mobile", "Toutes ces réponses"], 3),
        ("Quel studio a créé 'Fortnite' ?", ["Epic Games", "Blizzard", "Ubisoft", "EA"], 0),
        ("Quel est le héros emblématique de Sonic ?", ["Un hérisson", "Un lapin", "Une tortue", "Un renard"], 0),
        ("Quelle série de jeux met en scène Geralt de Riv ?", ["Skyrim", "The Witcher", "Mass Effect", "Cyberpunk"], 1),
        ("Combien de vies Mario a-t-il au début de la plupart des jeux ?", ["1", "2", "3", "4"], 2),
        ("Quel jeu a pour but de construire des builds et survivre la nuit ?", ["Terraria", "Minecraft", "Stardew Valley", "Don't Starve"], 1),
    ],
    "france": [
        ("Quelle est la population approximative de la France ?", ["55 millions", "60 millions", "68 millions", "75 millions"], 2),
        ("Quel est le plus haut sommet de France ?", ["Mont Ventoux", "Mont Blanc", "Pic du Midi", "Barre des Écrins"], 1),
        ("Quel est le fleuve qui traverse Paris ?", ["Rhône", "Loire", "Seine", "Garonne"], 2),
        ("Combien de régions compte la France métropolitaine ?", ["10", "13", "15", "18"], 1),
        ("Quelle est la plus grande ville de France après Paris ?", ["Lyon", "Marseille", "Toulouse", "Nice"], 1),
        ("Quel est le plat emblématique de Marseille ?", ["Cassoulet", "Bouillabaisse", "Ratatouille", "Quiche"], 1),
        ("Quel est le symbole national de la France ?", ["L'aigle", "Le lion", "Le coq", "L'aigle impérial"], 2),
        ("Combien de départements compte la France ?", ["95", "96", "100", "101"], 3),
        ("Quel est le plus long fleuve de France ?", ["Seine", "Rhône", "Loire", "Garonne"], 2),
        ("Quelle est la monnaie de la France ?", ["Franc", "Euro", "Livre", "Dollar"], 1),
        ("Quelle ville est surnommée 'la capitale des Gaules' ?", ["Paris", "Bordeaux", "Lyon", "Nantes"], 2),
        ("Quel fromage est originaire de Normandie ?", ["Roquefort", "Camembert", "Comté", "Reblochon"], 1),
        ("Combien de fois la France a-t-elle gagné la Coupe du monde ?", ["Une", "Deux", "Trois", "Quatre"], 1),
        ("Quel est le monument le plus visité de France ?", ["Tour Eiffel", "Louvre", "Notre-Dame", "Château de Versailles"], 0),
        ("Quelle est la spécialité culinaire de l'Alsace ?", ["La choucroute", "La bouillabaisse", "La ratatouille", "La quiche lorraine"], 0),
    ],
}


async def play_quiz_generic(ctx, category: str):
    questions = QUIZ_BANK[category]
    random.shuffle(questions)
    score = 0
    total = 5
    await ctx.send(
        f"🧠 **Quiz {category}** — {total} questions à choix multiples.\n"
        "Réponds avec le numéro de la bonne réponse (1-4)."
    )
    for i, (q, choices, answer) in enumerate(questions[:total]):
        lines = "\n".join(f"{j + 1}. {c}" for j, c in enumerate(choices))
        msg = await ctx.send(f"**Q{i + 1}/{total}** : {q}\n{lines}")
        # On utilise les réactions 1-4
        res = await utils.wait_reaction(ctx, msg, list(utils.REACTIONS_NUM[:4]), timeout=45, allowed=[ctx.author.id])
        if res is None:
            return await ctx.send("⏱️ Temps écoulé. Quiz terminé.")
        user_choice = utils.REACTIONS_NUM.index(res)  # 0-3
        if user_choice == answer:
            score += 1
            await ctx.send(f"✅ Bonne réponse ! (Score : {score}/{i + 1})")
        else:
            correct = choices[answer]
            await ctx.send(f"❌ Raté. La bonne réponse était : **{correct}** (Score : {score}/{i + 1})")
    await ctx.send(f"🏁 **Quiz {category} terminé : {score}/{total} !**")


_gen_funcs = {}


def _make_quiz_play(cat):
    async def _play(ctx):
        await play_quiz_generic(ctx, cat)
    return _play


for _cat in QUIZ_BANK:
    game_registry.register(
        Game(
            name=f"quiz_{_cat}",
            title=f"Quiz {_cat.capitalize()}",
            category="Quiz",
            description=f"5 questions à choix multiples sur {_cat}.",
            play=_make_quiz_play(_cat),
            aliases=[_cat, f"quiz{_cat}"],
            duration="2-3 min",
        )
    )
