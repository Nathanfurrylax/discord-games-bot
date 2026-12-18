"""Catégories de quiz supplémentaires (format data-driven)."""

from __future__ import annotations

import random

import games.utils as utils
from games.base import Game
from games.registry import game_registry
from games.quiz_games import play_quiz_generic

EXTRA_QUIZ = {
    "technologie": [
        ("Qui a fondé Apple ?", ["Bill Gates", "Steve Jobs", "Mark Zuckerberg", "Elon Musk"], 1),
        ("Que signifie 'IA' ?", ["Innovation Automatique", "Intelligence Artificielle", "Intégration Avancée", "Internet Avancé"], 1),
        ("Quelle entreprise a créé Windows ?", ["Apple", "Google", "Microsoft", "IBM"], 2),
        ("Quel est le langage de programmation créé par Guido van Rossum ?", ["Java", "C++", "Python", "Ruby"], 2),
        ("Que veut dire 'URL' ?", ["Universal Resource Link", "Uniform Resource Locator", "Unique Reference Locator", "United Response Link"], 1),
        ("Quelle est la principale puce fabriquée par NVIDIA ?", ["Intel Core", "Ryzen", "GPU", "ARM"], 2),
        ("Quel réseau social a popularisé le hashtag ?", ["Facebook", "Twitter", "Instagram", "Snapchat"], 1),
        ("Combien de bits dans un octet ?", ["4", "8", "16", "32"], 1),
        ("Quel est le navigateur le plus utilisé ?", ["Firefox", "Safari", "Chrome", "Edge"], 2),
        ("Que signifie SOS en informatique de secours ?", ["Save Our Souls", "Système d'Opération Sécurisé", "Stabilisation", "Simulation"], 0),
    ],
    "cuisine": [
        ("Quel pays est célèbre pour le sushi ?", ["Chine", "Corée", "Japon", "Thaïlande"], 2),
        ("Quelle est la base principale du houmous ?", ["Haricots rouges", "Pois chiches", "Lentilles", "Fèves"], 1),
        ("Quel fromage est troué ?", ["Brie", "Camembert", "Emmental", "Roquefort"], 2),
        ("Qu'elle est l'ingrédient principal de la ratatouille ?", ["Tomates, courgettes, aubergines", "Pommes de terre", "Pâtes", "Riz"], 0),
        ("Quel aliment est fermenté ?", ["Le lait", "Le yaourt", "La crème", "Le beurre"], 1),
        ("Quelle épice donne sa couleur au curry ?", ["Paprika", "Curcuma", "Safran", "Cannelle"], 1),
        ("Dans quel pays est née la pizza ?", ["Grèce", "Espagne", "Italie", "France"], 2),
        ("Quel est le principal ingrédient du guacamole ?", ["Tomate", "Oignon", "Avocat", "Citron vert"], 2),
        ("Qu'est-ce qu'un sashimi ?", ["Poisson cru en tranches", "Rouleau de riz", "Beignet", "Soupe"], 0),
        ("Quel dessert est composé de meringue et de crème ?", ["Éclair", "Opéra", "Mille-feuille", "Île flottante"], 3),
    ],
    "nature": [
        ("Quel est l'arbre le plus haut du monde ?", ["Séquoia", "Baobab", "Chêne", "Palmier"], 0),
        ("Combien de saisons y a-t-il ?", ["2", "3", "4", "5"], 2),
        ("Quel est le plus grand récif corallien ?", ["Barrière de corail de la Réunion", "Grande Barrière de corail", "Récif de Tubbataha", "Récif de l'Atlantique"], 1),
        ("Quel phénomène crée les arcs-en-ciel ?", ["Réfraction de la lumière", "Vent", "Patique de pluie", "Chaleur"], 0),
        ("Combien de pattes a une abeille ?", ["4", "6", "8", "10"], 1),
        ("Quel est le plus grand désert du monde (froid) ?", ["Sahara", "Antarctique", "Gobi", "Atacama"], 1),
        ("Quel champignon est toxique ?", ["Girolle", "Cèpe", "Amanite phalloïde", "Morille"], 2),
        ("Quelle est la plus grande fleur du monde ?", ["Rafflesia", "Tournesol", "Nénuphar géant", "Rose"], 0),
        ("Quel gaz produit la photosynthèse pour les plantes ?", ["Azote", "Oxygène", "Carbone", "Hydrogène"], 1),
        ("Quel est l'animal le plus long du monde ?", ["Baleine bleue", "Ver ruban", "Requin baleine", "Calmar géant"], 1),
    ],
    "langues": [
        ("Combien de langues officielles compte l'ONU ?", ["4", "5", "6", "7"], 2),
        ("Quelle est la langue la plus parlée au monde ?", ["Anglais", "Espagnol", "Mandarin", "Hindi"], 2),
        ("Quel mot français vient du latin 'habere' (avoir) ?", ["Étudier", "Avoir", "Aller", "Venir"], 1),
        ("Comment dit-on 'bonjour' en espagnol ?", ["Hello", "Buenos días", "Guten Tag", "Ciao"], 1),
        ("Quelle langue utilise l'alphabet cyrillique ?", ["Allemand", "Italien", "Russe", "Arabe"], 2),
        ("Quel est le pluriel de 'cheval' ?", ["Chevals", "Chevaux", "Chevals", "Chevaus"], 1),
        ("Combien de lettres comporte l'alphabet français ?", ["24", "25", "26", "27"], 2),
        ("Que veut dire 'bon appétit' en italien ?", ["Buon appetito", "Buen provecho", "Guten Appetit", "Bom apetite"], 0),
        ("Quel est le contraire de 'rapide' ?", ["Lent", "Vite", "Tout", "Proche"], 0),
        ("Comment appelle-t-on une personne qui parle deux langues ?", ["Monolingue", "Bilingue", "Trilingue", "Polyglotte"], 1),
    ],
    "economie": [
        ("Quelle est la monnaie du Royaume-Uni ?", ["Euro", "Dollar", "Livre sterling", "Franc"], 2),
        ("Que veut dire PIB ?", ["Produit Intérieur Brut", "Produit International Brut", "Prix Intérieur Brut", "Produit Interne Brut"], 0),
        ("Quel est le pays avec la plus grosse économie ?", ["Chine", "Japon", "Allemagne", "États-Unis"], 3),
        ("Quelle banque centrale gère l'euro ?", ["FED", "BCE", "Banque mondiale", "FMI"], 1),
        ("Que signifie un 'taux d'intérêt' ?", ["Le coût de l'argent emprunté", "Le prix des actions", "L'inflation", "Le cours du change"], 0),
        ("Quelle est la plus ancienne monnaie encore utilisée ?", ["Livre sterling", "Euro", "Yen", "Dollar"], 2),
        ("Qu'est-ce que l'inflation ?", ["La hausse générale des prix", "La baisse des prix", "Le chômage", "La croissance"], 0),
        ("Quelle bourse est située à New York ?", ["NASDAQ", "Dom", "Bourse de Shanghai", "Bourse de Londres"], 0),
        ("Combien de centimes dans un euro ?", ["60", "100", "120", "200"], 1),
        ("Quel terme désigne l'argent que paie un État sur ses dettes ?", ["Dividende", "Coupon", "Intérêts", "Prime"], 2),
    ],
    "science_espace": [
        ("Combien de temps met la lumière pour aller du Soleil à la Terre ?", ["1 minute", "8 minutes", "30 minutes", "1 heure"], 1),
        ("Quelle planète a les anneaux les plus visibles ?", ["Mars", "Neptune", "Saturne", "Uranus"], 2),
        ("Quel est le nom de notre galaxie ?", ["Andromède", "Voie lactée", "Sombrero", "Triangulum"], 1),
        ("Combien d'humains ont marché sur la Lune (au total) ?", ["3", "6", "9", "12"], 3),
        ("Qu'est-ce qu'une étoile ?", ["Une boule de gaz incandescent", "Une planète", "Une lune", "Un astéroïde"], 0),
        ("Quel est le nom de la première station spatiale ?", ["Saliout", "Mir", "ISS", "Skylab"], 0),
        ("Combien de temps dure une journée sur Mars (approx.) ?", ["12h", "18h", "24h37min", "36h"], 2),
        ("Quel télescope spatial a été lancé en 1990 ?", ["Hubble", "James Webb", "Chandra", "Kepler"], 0),
        ("Combien y a-t-il de lunes connues autour de Jupiter (approx.) ?", ["10", "30", "60", "95"], 3),
        ("Quelle est la planète la plus géante du système solaire ?", ["Terre", "Saturne", "Jupiter", "Neptune"], 2),
    ],
    "mythologie": [
        ("Qui est le roi des dieux grecs ?", ["Poséidon", "Hadès", "Zeus", "Apollon"], 2),
        ("Quel est le cheval ailé de la mythologie grecque ?", ["Pégase", "Licorne", "Centaure", "Minotaure"], 0),
        ("Qui est la déesse de la sagesse ?", ["Aphrodite", "Athéna", "Artémis", "Héra"], 1),
        ("Quel héros grec a vaincu le Minotaure ?", ["Hercule", "Achille", "Thésée", "Persée"], 2),
        ("Combien de travaux Hercule a-t-il accomplis ?", ["10", "12", "15", "20"], 1),
        ("Quel dieu romain est l'équivalent de Zeus ?", ["Jupiter", "Mars", "Mercure", "Neptune"], 0),
        ("Qui est le dieu de la guerre en mythologie grecque ?", ["Arès", "Hadès", "Dionysos", "Héphaïstos"], 0),
        ("Quelle créature a une tête de femme et un corps d'oiseau ?", ["Sirène", "Harpie", "Gorgone", "Chimère"], 1),
        ("Quel est le chien à trois têtes gardant les Enfers ?", ["Cerbère", "Hydre", "Ladon", "Sphinx"], 0),
        ("Qui a ouvert la boîte contenant tous les maux ?", ["Pandore", "Psyché", "Eurydice", "Daphné"], 0),
    ],
    "arts": [
        ("Qui a sculpté 'David' ?", ["Donatello", "Léonard de Vinci", "Michel-Ange", "Bramante"], 2),
        ("Quel musée abrite 'La Joconde' ?", ["Musée d'Orsay", "Le Louvre", "Metropolitan Museum", "Prado"], 1),
        ("Qui a peint 'La Nuit étoilée' ?", ["Monet", "Picasso", "Van Gogh", "Cézanne"], 2),
        ("Quel est le mouvement artistique de 'L'Impression, soleil levant' ?", ["Cubisme", "Impressionsnisme", "Surréalisme", "Baroque"], 1),
        ("Qui est célèbre pour ses peintures au drip painting ?", ["Jackson Pollock", "Andy Warhol", "Salvador Dalí", "Renoir"], 0),
        ("Quel artiste a peint 'Guernica' ?", ["Dalí", "Matisse", "Picasso", "Kandinsky"], 2),
        ("Dans quel pays est né Léonard de Vinci ?", ["France", "Espagne", "Italie", "Allemagne"], 2),
        ("Quel tableau célèbre se trouve dans l'Abbaye de la Chapelle Sixtine ?", ["La Création d'Adam", "Le Déluge", "Le Jugement dernier", "La Vierge"], 0),
        ("Qui a peint 'Le Cri' ?", ["Klimt", "Munch", "Gauguin", "Seurat"], 1),
        ("Quelle est la plus ancienne forme d'art connue ?", ["Peinture rupestre", "Sculpture", "Musique", "Poterie"], 0),
    ],
    "informatique": [
        ("Quel langage est utilisé pour les pages web ?", ["Python", "HTML", "C++", "Swift"], 1),
        ("Que signifie CPU ?", ["Central Processing Unit", "Computer Personal Unit", "Central Program Unit", "Control Processing Utility"], 0),
        ("Quelle est la mémoire volatile d'un ordinateur ?", ["Disque dur", "SSD", "RAM", "Cache"], 2),
        ("Quel est le système d'exploitation par défaut sur les iPhone ?", ["Android", "Windows", "iOS", "Linux"], 2),
        ("Combien de bits dans un caractère ASCII ?", ["4", "7", "8", "16"], 2),
        ("Quel format est un fichier image ?", [".txt", ".jpg", ".mp3", ".docx"], 1),
        ("Que veut dire 'bug' ?", ["Un insecte", "Une erreur de programmation", "Un virus", "Un plantage volontaire"], 1),
        ("Quel est le raccourci pour copier sur Windows ?", ["Ctrl+V", "Ctrl+C", "Ctrl+X", "Ctrl+P"], 1),
        ("Quelle entreprise développe le logiciel Photoshop ?", ["Google", "Apple", "Adobe", "Microsoft"], 2),
        ("Quel protocole sécurise les sites web ?", ["FTP", "HTTP", "HTTPS", "SMTP"], 2),
    ],
    "football": [
        ("Combien de joueurs par équipe sur le terrain (foot) ?", ["9", "10", "11", "12"], 2),
        ("Qui a remporté la Coupe du monde 2018 ?", ["Allemagne", "Brésil", "France", "Argentine"], 2),
        ("Quel club a gagné la Ligue des champions 2023 ?", ["Real Madrid", "Manchester City", "Bayern Munich", "Liverpool"], 1),
        ("Qui est surnommé 'La Pulga' ?", ["Cristiano Ronaldo", "Neymar", "Lionel Messi", "Kylian Mbappé"], 2),
        ("Combien de fois le Brésil a-t-il gagné la Coupe du monde ?", ["3", "4", "5", "6"], 2),
        ("En combien de temps dure une mi-temps ?", ["30 min", "45 min", "60 min", "90 min"], 1),
        ("Que signifie un carton rouge ?", ["Avertissement", "Exclusion du terrain", "Remplacement", "But validé"], 1),
        ("Quelle légende argantine est connue pour 'la Main de Dieu' ?", ["Messi", "Maradona", "Baggio", "Ronaldo"], 1),
        ("Combien de changements sont autorisés par équipe en Ligue 1 ?", ["3", "4", "5", "6"], 2),
        ("Quel pays a organisé l'Euro 2024 ?", ["France", "Angleterre", "Allemagne", "Pologne"], 2),
    ],
    "cinema_france": [
        ("Qui a réalisé 'Intouchables' ?", ["Olivier Nakache et Éric Toledano", "Luc Besson", "François Ozon", "Mathieu Kassovitz"], 0),
        ("Quel acteur joue dans 'Astérix et Obélix' ?", ["Gérard Depardieu", "Jean Dujardin", "Alain Delon", "Omar Sy"], 0),
        ("Quel réalisateur est connu pour 'Le Cinquième Élément' ?", ["Claude Lelouch", "Luc Besson", "Jean-Pierre Jeunet", "Bertrand Tavernier"], 1),
        ("Quel film français a gagné la Palme d'or en 2019 ?", ["Parasite", "L'Adieu à la nuit", "Les Misérables", "Douleur et Gloire"], 2),
        ("Qui a réalisé 'Amélie Poulain' ?", ["Luc Besson", "Jean-Pierre Jeunet", "Cédric Klapisch", "Guillaume Canet"], 1),
        ("Quel acteur a joué dans 'Ne le dis à personne' ?", ["Vincent Cassel", "François Cluzet", "Gilles Lellouche", "Benoît Magimel"], 1),
        ("Quelle comédie de 2011 met en scène des vacances en famille ?", ["Qu'est-ce qu'on a fait au Bon Dieu ?", "Bienvenue chez les Ch'tis", "La Vie très privée de Mr Sim", "Le Père Noël"], 0),
        ("Qui a réalisé 'La Haine' ?", ["Mathieu Kassovitz", "Jean-Jacques Beineix", "Patrice Leconte", "Jacques Audiard"], 0),
        ("Quel film d'animation français a remporté un Oscar ?", ["Le Roi et l'Oiseau", "Kirikou", "Ernest et Célestine", "L'Illusionniste"], 2),
        ("Quelle actrice a joué dans 'Jeux d'enfants' ?", ["Marion Cotillard", "Élodie Bouchez", "Mélanie Laurent", "Audrey Tautou"], 3),
    ],
}


def _make_extra_quiz_play(cat):
    async def _play(ctx):
        await play_quiz_generic(ctx, cat)
    return _play


for _cat, _questions in EXTRA_QUIZ.items():
    # injecte dans la banque principale pour réutiliser la logique générique
    from games.quiz_games import QUIZ_BANK
    QUIZ_BANK[_cat] = _questions
    game_registry.register(
        Game(
            name=f"quiz_{_cat}",
            title=f"Quiz {_cat.capitalize()}",
            category="Quiz",
            description=f"5 questions à choix multiples sur {_cat}.",
            play=_make_extra_quiz_play(_cat),
            aliases=[_cat],
            duration="2-3 min",
        )
    )
