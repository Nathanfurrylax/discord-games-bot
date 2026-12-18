import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { normalizeText, randomChoice, randomSample, shuffle, waitText } from "./utils.js";

const WORDS = [
  "chat", "chien", "arbre", "maison", "soleil", "lune", "pluie", "neige",
  "ordinateur", "telephone", "ecran", "clavier", "souris", "internet",
  "banane", "abricot", "cerise", "datte", "kiwi", "mangue", "orange", "poire",
  "girafe", "elephant", "lion", "tigre", "zebre", "singe", "panda", "koala",
  "avion", "train", "voiture", "velo", "bateau", "fusee", "helicoptere",
  "chocolat", "vanille", "fraise", "caramel", "noisette", "cafe", "the",
  "montagne", "ocean", "desert", "foret", "riviere", "volcan", "glacier",
  "boulangerie", "bibliotheque", "hopital", "ecole", "parc", "marche",
  "pyramide", "colisee", "tour", "chateau", "pont", "phare",
  "dragon", "phoenix", "licorne", "griffon", "sirene", "cyclope",
  "hippopotame", "crocodile", "rhinoceros", "gazelle",
  "artiste", "musicien", "peintre", "sculpteur", "poete", "ecrivain",
  "champignon", "tomate", "concombre", "courgette", "aubergine",
  "papillon", "libellule", "coccinelle", "abeille", "fourmi",
  "guitare", "piano", "violon", "trompette", "batterie", "flute",
  "sport", "football", "basket", "tennis", "rugby", "handball",
];

const HANGMAN_STAGES = [
  "```\n  +---+\n      |\n      |\n      |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n      |\n      |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n  |   |\n      |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n /|   |\n      |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n /|\\  |\n      |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n /|\\  |\n /    |\n      |\n      |\n=========```",
  "```\n  +---+\n  O   |\n /|\\  |\n / \\  |\n      |\n      |\n=========```",
];

async function playPendu(ctx: GameContext): Promise<void> {
  const word = randomChoice(WORDS);
  const normWord = normalizeText(word);
  const guess: string[] = Array.from(word, (ch) => (ch === "-" ? "-" : "_"));
  let wrong = 0;
  const used = new Set<string>();
  await ctx.send(
    `😵 **Pendu** — ${word.length} lettres.\n${HANGMAN_STAGES[0]}\n\`${guess.join(" ")}\`\nEnvoie une lettre ou un mot complet.`
  );
  while (wrong < 6) {
    const m = await waitText(ctx, 60);
    if (!m) {
      await ctx.send(`⏱️ Temps écoulé. Le mot était : \`${word}\``);
      return;
    }
    const ans = normalizeText(m.content);
    if (ans.length === 1 && /^[a-z]$/.test(ans)) {
      if (used.has(ans)) {
        await ctx.send("⏩ Lettre déjà essayée.");
        continue;
      }
      used.add(ans);
      if (normWord.includes(ans)) {
        for (let i = 0; i < normWord.length; i++) {
          if (normWord[i] === ans) guess[i] = ans;
        }
        await ctx.send(`✅ **${ans}** est dans le mot !\n\`${guess.join(" ")}\``);
      } else {
        wrong++;
        await ctx.send(
          `❌ **${ans}** n'y est pas.\n${HANGMAN_STAGES[wrong]}\n\`${guess.join(" ")}\``
        );
      }
    } else if (ans.length === word.length && ans === normWord) {
      await ctx.send(`🎉 **Bravo ! Le mot était \`${word}\`.**`);
      return;
    } else {
      await ctx.send("Envoie une lettre ou le mot complet.");
    }
    if (!guess.includes("_")) {
      await ctx.send(`🎉 **Tu as trouvé : \`${word}\` !**`);
      return;
    }
  }
  await ctx.send(`💀 Pendu ! Le mot était **\`${word}\`**.`);
}

async function playAnagrammes(ctx: GameContext): Promise<void> {
  const word = randomChoice(WORDS.filter((w) => w.length >= 4));
  const anagram = shuffle(word.split("")).join("");
  await ctx.send(
    `🔀 **Anagrammes**\nTrouve le mot : **\`${anagram}\`**\nEnvoie ta réponse (sans accents).`
  );
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. C'était \`${word}\`.`);
    return;
  }
  if (normalizeText(m.content) === normalizeText(word)) {
    await ctx.send(`🎉 Exactement, \`${word}\` ! Bien joué.`);
  } else {
    await ctx.send(`😅 Ce n'était pas ça. La réponse était \`${word}\`.`);
  }
}

async function playLettresMelangees(ctx: GameContext): Promise<void> {
  const word = randomChoice(WORDS);
  const shuffled = shuffle(word.split("")).join("");
  await ctx.send(`🔠 **Lettres mélangées**\nReconstitue : **\`${shuffled}\`**\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. C'était \`${word}\`.`);
    return;
  }
  if (normalizeText(m.content) === normalizeText(word)) {
    await ctx.send(`🎉 Parfait, \`${word}\` !`);
  } else {
    await ctx.send(`😅 Raté, la réponse était \`${word}\`.`);
  }
}

async function playMotLong(ctx: GameContext): Promise<void> {
  const letters = randomSample("ABCDEFGHIJKLMNOPQRSTUVWXYZ".split(""), 9);
  await ctx.send(
    `📏 **Mot le plus long**\nAvec ces lettres **\`${letters.join(" ")}\`**, ` +
      "forme le mot le plus long possible.\nEnvoie ton mot (un seul essai)."
  );
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const ans = normalizeText(m.content);
  const valid = [...ans].every(
    (ch) => letters.includes(ch.toUpperCase()) || "eaiou".includes(ch)
  );
  if (valid && ans.length >= 3) {
    await ctx.send(`✅ Mot de **${ans.length}** lettres accepté. Bien joué !`);
  } else {
    await ctx.send("ℹ️ Assure-toi d'utiliser les lettres proposées (min 3).");
  }
}

const CATEGORIES_BAC = ["Prénom", "Ville", "Animal", "Métier", "Fruit", "Couleur", "Marque", "Sport"];

async function playPetitBac(ctx: GameContext): Promise<void> {
  const letter = randomChoice("ABCDEFGHIJKLMNOPRSTUV".split(""));
  await ctx.send(
    `📝 **Petit Bac**\nLettre : **\`${letter}\`**\nCatégories : ${CATEGORIES_BAC.join(", ")}\n` +
      "Envoie tes réponses séparées par des virgules (ex : `Paul, Paris, Panda, ...`)."
  );
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const answers = m.content.split(",").map((a) => a.trim());
  const filled = answers.filter((a) => a && normalizeText(a).startsWith(letter.toLowerCase())).length;
  await ctx.send(
    `📊 Tu as rempli **${filled}** catégorie(s) avec la lettre ${letter}. Score : ${filled}/${CATEGORIES_BAC.length}`
  );
}

async function playShiritori(ctx: GameContext): Promise<void> {
  const used: string[] = [];
  let current = randomChoice(WORDS);
  used.push(current);
  await ctx.send(
    `🔗 **Shiritori**\nJe commence : **\`${current}\`**\n` +
      "Envoie un mot commençant par la dernière lettre du mot précédent."
  );
  for (let i = 0; i < 20; i++) {
    const m = await waitText(ctx, 60);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé. Tu perds ce tour.");
      return;
    }
    const ans = normalizeText(m.content);
    if (!ans) {
      await ctx.send("Envoie un mot.");
      continue;
    }
    if (used.includes(ans)) {
      await ctx.send("❌ Mot déjà utilisé !");
      continue;
    }
    if (ans[0] !== current[current.length - 1]) {
      await ctx.send(`❌ Ton mot doit commencer par **\`${current[current.length - 1]}\`**.`);
      continue;
    }
    used.push(ans);
    current = ans;
    const candidates = WORDS.filter(
      (w) => w[0] === current[current.length - 1] && !used.includes(w)
    );
    if (candidates.length === 0) {
      await ctx.send("🏆 Je suis à court de mots ! Tu gagnes !");
      return;
    }
    const nextWord = randomChoice(candidates);
    used.push(nextWord);
    current = nextWord;
    await ctx.send(`🤖 \`${nextWord}\`\nÀ toi (mot commençant par \`${current[current.length - 1]}\`).`);
  }
  await ctx.send("🛑 Fin de partie. Bon score !");
}

const wordGames = [
  new Game({
    name: "pendu",
    title: "Pendu",
    category: "Mots",
    description: "Devine le mot caché lettre par lettre avant d'être pendu.",
    play: playPendu,
    aliases: ["hangman", "pendue"],
    duration: "3-4 min",
  }),
  new Game({
    name: "anagrammes",
    title: "Anagrammes",
    category: "Mots",
    description: "Retrouve le mot à partir de lettres mélangées.",
    play: playAnagrammes,
    aliases: ["anagramme"],
    duration: "1 min",
  }),
  new Game({
    name: "lettres_melangees",
    title: "Lettres mélangées",
    category: "Mots",
    description: "Reconstitue le mot à partir de lettres en désordre.",
    play: playLettresMelangees,
    aliases: ["melange", "scramble"],
    duration: "1 min",
  }),
  new Game({
    name: "mot_plus_long",
    title: "Mot le plus long",
    category: "Mots",
    description: "Forme le mot le plus long avec 9 lettres tirées au sort.",
    play: playMotLong,
    aliases: ["motpluslong", "longest_word"],
    duration: "1-2 min",
  }),
  new Game({
    name: "petit_bac",
    title: "Petit Bac",
    category: "Mots",
    description: "Remplis les catégories avec une lettre imposée.",
    play: playPetitBac,
    aliases: ["bac", "petitbac"],
    duration: "1-2 min",
  }),
  new Game({
    name: "shiritori",
    title: "Shiritori",
    category: "Mots",
    description: "Enchaîne les mots : chaque mot commence par la dernière lettre du précédent.",
    play: playShiritori,
    aliases: ["chaine_mots", "shiritori_fr"],
    duration: "2-3 min",
  }),
];

for (const g of wordGames) gameRegistry.register(g);
