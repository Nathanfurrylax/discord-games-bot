import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomSample, shuffle, waitText } from "./utils.js";

async function playTabou(ctx: GameContext): Promise<void> {
  const words = [
    "pomme", "voiture", "chat", "ordinateur", "plage", "école", "hiver",
    "chocolat", "football", "musique", "montagne", "livre", "vacances",
    "anniversaire", "chanson", "soleil", "pizza", "train",
  ];
  const word = randomChoice(words);
  await ctx.send(
    `🚫 **Tabou**\nLe mot à faire deviner est **\`${word}\`**.\n` +
      "Décris-le sans utiliser le mot lui-même ni ses dérivés. Les autres joueurs doivent deviner."
  );
}

async function playAssociations(ctx: GameContext): Promise<void> {
  const seed = randomChoice([
    "mer", "nuit", "feu", "fleur", "voyage", "travail",
    "famille", "pluie", "fête", "sport", "musique", "faim",
  ]);
  await ctx.send(
    `🧠 **Associations**\nLe mot de départ est **\`${seed}\`**.\nEnvoie le premier mot qui te vient à l'esprit !`
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Pas de réponse.");
    return;
  }
  await ctx.send(`💡 **${seed}** → **${m.content.trim()}**... Intéressant !`);
}

async function playBacTwo(ctx: GameContext): Promise<void> {
  const letter = randomChoice("ABCDEFGHIJKLMNOPRSTUVZ".split(""));
  const cats = ["Animal", "Pays", "Prénom", "Fruit", "Métier", "Couleur"];
  await ctx.send(
    `📝 **Petit Bac Express**\nLettre **\`${letter}\`** — Catégories : ${cats.join(", ")}\n` +
      "Envoie tes réponses séparées par des virgules (ex : `Ane, Allemagne, ...`)."
  );
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const answers = m.content.split(",").map((a) => a.trim());
  const filled = answers.filter((a) => a && a.toLowerCase().startsWith(letter.toLowerCase())).length;
  await ctx.send(`📊 ${filled}/${cats.length} catégories remplies avec la lettre ${letter}.`);
}

async function playPalindrome(ctx: GameContext): Promise<void> {
  const words = ["radar", "kayak", "été", "ressasser", "elle", "ici", "gag", "papa", "non", "tôt"];
  const pal = words.filter((w) => w === w.split("").reverse().join(""));
  const word = randomChoice(pal);
  await ctx.send(
    `🔄 **Palindrome**\nQue donne **\`${word}\`** à l'envers ?\nRéponse : \`${word.split("").reverse().join("")}\` — c'est un palindrome !`
  );
}

async function playAnagrammeVite(ctx: GameContext): Promise<void> {
  const base = randomChoice([
    "pomme", "arbre", "maison", "école", "fleur", "chien",
    "ciel", "rivière", "fromage", "guitare",
  ]);
  const shuffled = shuffle(base.split("")).join("");
  await ctx.send(`⚡ **Anagramme express**\nReconstitue le mot : **\`${shuffled}\`**\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. C'était \`${base}\`.`);
    return;
  }
  if (m.content.trim().toLowerCase() === base) await ctx.send(`🎉 Parfait, \`${base}\` !`);
  else await ctx.send(`😅 C'était \`${base}\`.`);
}

async function playChaosMots(ctx: GameContext): Promise<void> {
  const words = randomSample(
    ["soleil", "pluie", "vent", "mer", "montagne", "forêt", "désert", "rivière", "volcan", "glacier"],
    4
  );
  await ctx.send(
    `🌪️ **Chaos de mots**\nClasse ces mots de l'élément le plus chaud au plus froid :\n${words.join(", ")}\nEnvoie ta réponse dans l'ordre.`
  );
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Pas de réponse.");
    return;
  }
  await ctx.send("✅ Ordre reçu ! (Vérification simplifiée — discutez-en !)");
}

async function playHistoireCommunes(ctx: GameContext): Promise<void> {
  const words = randomSample(
    ["chat", "lune", "château", "trésor", "forêt", "sorcier", "rivière", "chevalier", "fée", "dragon"],
    5
  );
  await ctx.send(
    `📖 **Histoire commune**\nCompose une phrase avec ces mots :\n${words.join(", ")}\nEnvoie ta création !`
  );
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send("⏱️ Pas de réponse.");
    return;
  }
  await ctx.send("✨ Chaque phrase est une aventure ! (Aucun jugement ici !)");
}

async function playCommentPlutot(ctx: GameContext): Promise<void> {
  const pairs: [string, string][] = [
    ["être riche mais malheureux", "être pauvre mais heureux"],
    ["voyager en avion", "voyager en bateau"],
    ["avoir un chien", "avoir un chat"],
    ["lire un livre", "regarder un film"],
    ["manger sucré", "manger salé"],
    ["vivre en ville", "vivre à la campagne"],
  ];
  const [a, b] = randomChoice(pairs);
  await ctx.send(`🤔 **Plutôt...**\n1️⃣ ${a}\n2️⃣ ${b}\nEnvoie \`1\` ou \`2\`.`);
  const m = await waitText(ctx, 30);
  if (!m) await ctx.send("⏱️ Pas de choix... les deux c'est bien !");
  else await ctx.send("Choix noté ! Bonne chance pour convaincre les autres 👍");
}

const extraGames = [
  new Game({ name: "tabou", title: "Tabou", category: "Mots", description: "Fais deviner un mot sans le prononcer.", play: playTabou, aliases: ["mots_interdits"], duration: "2 min" }),
  new Game({ name: "associations", title: "Associations d'idées", category: "Mots", description: "Donne le premier mot qui te vient à l'esprit.", play: playAssociations, aliases: ["association"], duration: "30 s" }),
  new Game({ name: "petit_bac_express", title: "Petit Bac Express", category: "Mots", description: "Remplis 6 catégories avec une lettre tirée au sort.", play: playBacTwo, aliases: ["bacexpress"], duration: "1 min" }),
  new Game({ name: "palindrome", title: "Palindrome", category: "Mots", description: "Découvre des mots qui se lisent dans les deux sens.", play: playPalindrome, aliases: ["palindromes"], duration: "30 s" }),
  new Game({ name: "anagramme_express", title: "Anagramme express", category: "Mots", description: "Reconstitue rapidement le mot mélangé.", play: playAnagrammeVite, aliases: ["anagrammevite"], duration: "30 s" }),
  new Game({ name: "chaos_mots", title: "Chaos de mots", category: "Mots", description: "Classe des mots selon un critère logique.", play: playChaosMots, aliases: ["chaos"], duration: "1 min" }),
  new Game({ name: "histoire_commune", title: "Histoire commune", category: "Mots", description: "Compose une phrase avec des mots imposés.", play: playHistoireCommunes, aliases: ["histoire"], duration: "1 min" }),
  new Game({ name: "plutot", title: "Plutôt...", category: "Fête", description: "Choisis entre deux options impossibles.", play: playCommentPlutot, aliases: ["plutot_que"], duration: "30 s" }),
];

for (const g of extraGames) gameRegistry.register(g);
