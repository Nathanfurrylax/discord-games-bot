import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, waitText } from "./utils.js";

async function playOcOeil(ctx: GameContext): Promise<void> {
  const d1 = randomInt(1, 6);
  const d2 = randomInt(1, 6);
  await ctx.send(
    "👁️ **L'Œil**\nDeux dés ont été lancés en secret. La somme est entre 2 et 12.\nEnvoie ta prédiction de somme."
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. Les dés donnaient ${d1}+${d2}=${d1 + d2}.`);
    return;
  }
  const guess = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(guess)) {
    await ctx.send("❌ Envoie un nombre.");
    return;
  }
  if (guess === d1 + d2) {
    await ctx.send(`🎉 Exact ! ${d1}+${d2}=${d1 + d2}, œil de lynx !`);
  } else {
    const delta = Math.abs(guess - (d1 + d2));
    await ctx.send(`😅 C'était ${d1}+${d2}=${d1 + d2}.${delta === 1 ? " (si proche !)" : ""}`);
  }
}

async function playDoubleDes(ctx: GameContext): Promise<void> {
  await ctx.send("🎲 **Double dé**\nLance les dés et tente un double !");
  const d1 = randomInt(1, 6);
  const d2 = randomInt(1, 6);
  await ctx.send(`🎲 ${d1} et ${d2}`);
  if (d1 === d2) await ctx.send("🎉 **Double !** Tu gagnes le point.");
  else await ctx.send(`Pas de double cette fois. Total : ${d1 + d2}.`);
}

async function playYahtzeeMini(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🎲 **Yahtzee mini**\n3 lancers de 5 dés. Garde les bons, relance les autres.\nEnvoie `garde 1 2 3` pour garder des dés (numéros), ou `relance`."
  );
  let dice = Array.from({ length: 5 }, () => randomInt(1, 6));
  let keep: number[] = [];
  await ctx.send("🎲 Départ : " + dice.map((d) => `\`${d}\``).join(" "));
  for (let turn = 0; turn < 2; turn++) {
    const m = await waitText(ctx, 30);
    if (!m) break;
    if (m.content.trim().toLowerCase().startsWith("garde")) {
      const idxs = m.content.split(/\s+/).slice(1).map((x) => Number.parseInt(x, 10) - 1);
      keep = idxs.filter((i) => !Number.isNaN(i) && i >= 0 && i < 5).map((i) => dice[i]);
    }
    dice = [...keep, ...Array.from({ length: 5 - keep.length }, () => randomInt(1, 6))];
    await ctx.send("🎲 " + dice.map((d) => `\`${d}\``).join(" "));
  }
  const counts = [...new Set(dice)]
    .map((x) => dice.filter((d) => d === x).length)
    .sort((a, b) => b - a);
  let result = "Rien de spécial.";
  if (counts[0] === 5) result = "Yam's ! 🏆";
  else if (counts[0] === 4) result = "Carré ! 🎉";
  else if (counts[0] === 3 && counts[1] === 2) result = "Full ! 😎";
  else if (counts[0] >= 3) result = "Brelan ! 👍";
  else if (counts[0] === 2) result = "Une paire.";
  await ctx.send("Résultat : " + result);
}

async function playMenteurDes(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🃏 **Menteur**\nJe jette 5 dés et je te dis un résultat. Crois-moi ou conteste-moi !\nEnvoie `croire` ou `contester`."
  );
  const dice = Array.from({ length: 5 }, () => randomInt(1, 6));
  const real = [...dice].sort((a, b) => b - a);
  let lies = false;
  let claim = real;
  if (Math.random() < 0.4) {
    lies = true;
    claim = Array.from({ length: 5 }, () => randomInt(1, 6));
  }
  await ctx.send("🎲 Mes dés : " + claim.map((d) => `\`${d}\``).join(" "));
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const realStr = real.map((d) => `\`${d}\``).join(" ");
  if (m.content.trim().toLowerCase().startsWith("contester")) {
    if (lies) await ctx.send(`😳 Pris en flagrant délit ! Mes vrais dés étaient : ${realStr}. Tu gagnes.`);
    else await ctx.send("😇 J'étais honnête ! Tu as contesté à tort, je gagne.");
  } else {
    if (lies) await ctx.send(`🤑 Tu m'as cru... mais je mentais ! Mes vrais dés : ${realStr}. Je gagne.`);
    else await ctx.send("🤝 Tu as bien fait de me croire, j'étais honnête. Égalité.");
  }
}

const RANKS: Record<string, number> = {
  "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8,
  "9": 9, "10": 10, V: 11, D: 12, R: 13, As: 14,
};
const RANK_KEYS = Object.keys(RANKS);

async function playTrenteEtUn(ctx: GameContext): Promise<void> {
  const cards = Array.from({ length: 3 }, () => randomChoice(RANK_KEYS));
  let total = cards.reduce((s, c) => s + RANKS[c], 0);
  await ctx.send(
    `🃏 **31**\nTes cartes : ${cards.map((c) => `\`${c}\``).join(" ")} = **${total}**\n` +
      "But : approcher de 31. Envoie `ajouter` pour changer une carte, ou `rester`."
  );
  const m = await waitText(ctx, 30);
  if (m && m.content.trim().toLowerCase() === "ajouter") {
    const nc = randomChoice(RANK_KEYS);
    cards.shift();
    cards.push(nc);
    total = cards.reduce((s, c) => s + RANKS[c], 0);
    await ctx.send(`Nouvelle carte : \`${nc}\` → ${cards.map((c) => `\`${c}\``).join(" ")} = **${total}**`);
  }
  const botTotal = Array.from({ length: 3 }, () => RANKS[randomChoice(RANK_KEYS)]).reduce((a, b) => a + b, 0);
  await ctx.send(`🤖 Le bot a **${botTotal}**.`);
  const bonus = total === 31 ? 5 : total > 26 ? 3 : total > 21 ? 1 : 0;
  const bbonus = botTotal === 31 ? 5 : botTotal > 26 ? 3 : botTotal > 21 ? 1 : 0;
  if (total + bonus > botTotal + bbonus) await ctx.send("🏆 Tu gagnes ce tour !");
  else if (botTotal + bbonus > total + bonus) await ctx.send("🤖 Le bot gagne.");
  else await ctx.send("🤝 Égalité.");
}

async function playHauteCarte(ctx: GameContext): Promise<void> {
  await ctx.send("🃏 **Haute carte**\nChacun tire une carte, la plus haute gagne. Envoie `tirer`.");
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const p = randomChoice(RANK_KEYS);
  const b = randomChoice(RANK_KEYS);
  await ctx.send(`Toi : \`${p}\` | Bot : \`${b}\``);
  if (RANKS[p] > RANKS[b]) await ctx.send("🏆 Tu gagnes !");
  else if (RANKS[b] > RANKS[p]) await ctx.send("🤖 Je gagne.");
  else await ctx.send("🤝 Égalité.");
}

async function playCarteCachee(ctx: GameContext): Promise<void> {
  const current = randomChoice(RANK_KEYS);
  await ctx.send(
    `🎴 **Carte cachée**\nMa carte actuelle est \`${current}\`. Penses-tu que la suivante sera plus \`haute\` ou plus \`basse\` ?`
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const bet = m.content.trim().toLowerCase();
  const nxt = randomChoice(RANK_KEYS);
  await ctx.send(`La carte suivante est \`${nxt}\`.`);
  if ((bet.startsWith("hau") && RANKS[nxt] > RANKS[current]) || (bet.startsWith("bas") && RANKS[nxt] < RANKS[current])) {
    await ctx.send("🎉 Bonne prédiction !");
  } else {
    await ctx.send("😅 Dommage, le bot gagne.");
  }
}

async function playSommeHypothese(ctx: GameContext): Promise<void> {
  const seq = Array.from({ length: 5 }, () => randomInt(10, 99));
  const avg = Math.floor(seq.reduce((a, b) => a + b, 0) / seq.length);
  await ctx.send(`🔢 **Moyenne**\nTrouve la moyenne entière de : ${seq.join(", ")}\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. La moyenne était ${avg}.`);
    return;
  }
  const val = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(val)) await ctx.send("❌ Envoie un nombre.");
  else if (val === avg) await ctx.send("🎉 Parfait !");
  else await ctx.send(`😅 La moyenne était ${avg}.`);
}

async function playMultipleContext(ctx: GameContext): Promise<void> {
  const k = randomInt(2, 12);
  await ctx.send(`✖️ **Multiple**\nTrouve un multiple de **${k}** entre 1 et 100.\nEnvoie un nombre.`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const val = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(val)) await ctx.send("❌ Envoie un nombre.");
  else if (val % k === 0 && val >= 1 && val <= 100) await ctx.send(`✅ ${val} est bien un multiple de ${k}.`);
  else await ctx.send(`❌ ${val} n'est pas un multiple de ${k}.`);
}

async function playTheorieProbabilite(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🎲 **Probabilité**\nQuelle est la probabilité d'obtenir un 6 avec un dé équitable ? Réponds en fraction (ex : `1/6`)."
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  if (["1/6", "1 sur 6", "1/6 ~ 16.7%"].includes(m.content.trim())) await ctx.send("🎉 Exact ! 1/6.");
  else await ctx.send("La réponse était 1/6.");
}

const CAPITALS: [string, string][] = [
  ["France", "Paris"], ["Espagne", "Madrid"], ["Italie", "Rome"], ["Allemagne", "Berlin"],
  ["Angleterre", "Londres"], ["Portugal", "Lisbonne"], ["Belgique", "Bruxelles"],
  ["Suisse", "Berne"], ["Grèce", "Athènes"], ["Japon", "Tokyo"], ["Canada", "Ottawa"],
  ["Brésil", "Brasilia"], ["Argentine", "Buenos Aires"], ["Australie", "Canberra"],
];

async function playCapitale(ctx: GameContext): Promise<void> {
  const [country, capital] = randomChoice(CAPITALS);
  await ctx.send(`🌍 **Capitale**\nQuelle est la capitale de **${country}** ?`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. C'était ${capital}.`);
    return;
  }
  if (m.content.trim().toLowerCase() === capital.toLowerCase()) await ctx.send(`🎉 Exact : ${capital} !`);
  else await ctx.send(`😅 C'était ${capital}.`);
}

const DONNEES_CULTURE: [string, string][] = [
  ["Combien de côtés a un triangle ?", "3"],
  ["Quelle est la couleur du ciel par beau temps ?", "bleu"],
  ["Combien y a-t-il de jours dans une année bissextile ?", "366"],
  ["Combien de minutes dans une heure ?", "60"],
  ["Quel est le plus grand mammifère ?", "baleine"],
  ["Combien y a-t-il de saisons ?", "4"],
  ["Quelle est la planète la plus proche du soleil ?", "mercure"],
  ["Combien de doigts a un être humain (aux deux mains) ?", "10"],
  ["Quel est le contraire de 'grand' ?", "petit"],
  ["Combien de roues a une voiture classique ?", "4"],
];

async function playCultureExpress(ctx: GameContext): Promise<void> {
  const [q, a] = randomChoice(DONNEES_CULTURE);
  await ctx.send(`🧠 **Culture express**\n${q}\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. Réponse : ${a}.`);
    return;
  }
  if (m.content.trim().toLowerCase() === a.toLowerCase()) await ctx.send("🎉 Bonne réponse !");
  else await ctx.send(`😅 La réponse était : ${a}.`);
}

async function playDrapeau(ctx: GameContext): Promise<void> {
  const flags: [string, string][] = [
    ["🇫🇷", "France"], ["🇪🇸", "Espagne"], ["🇮🇹", "Italie"], ["🇩🇪", "Allemagne"],
    ["🇬🇧", "Royaume-Uni"], ["🇵🇹", "Portugal"], ["🇧🇪", "Belgique"],
    ["🇨🇭", "Suisse"], ["🇬🇷", "Grèce"], ["🇯🇵", "Japon"], ["🇨🇦", "Canada"],
    ["🇧🇷", "Brésil"], ["🇦🇷", "Argentine"], ["🇦🇺", "Australie"],
  ];
  const [flag, country] = randomChoice(flags);
  await ctx.send(`🚩 **Drapeau**\nÀ quel pays appartient ce drapeau ? ${flag}`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. C'était ${country}.`);
    return;
  }
  if (m.content.trim().toLowerCase() === country.toLowerCase()) await ctx.send(`🎉 Exact : ${country} !`);
  else await ctx.send(`😅 C'était ${country}.`);
}

const classicGames = [
  new Game({ name: "oc_oeil", title: "L'Œil", category: "Dés", description: "Devine la somme de deux dés lancés en secret.", play: playOcOeil, aliases: ["oeil", "devinette_des"], duration: "30 s" }),
  new Game({ name: "double_des", title: "Double dé", category: "Dés", description: "Lance deux dés et tente d'obtenir un double.", play: playDoubleDes, aliases: ["doubledes"], duration: "15 s" }),
  new Game({ name: "yahtzee_mini", title: "Yahtzee mini", category: "Dés", description: "3 lancers de 5 dés pour viser le meilleur score.", play: playYahtzeeMini, aliases: ["yatzee_mini"], duration: "1 min" }),
  new Game({ name: "menteur_des", title: "Menteur aux dés", category: "Dés", description: "Crois-tu le résultat annoncé par le bot ?", play: playMenteurDes, aliases: ["menteur"], duration: "1 min" }),
  new Game({ name: "trente_et_un", title: "31", category: "Cartes", description: "Approche de 31 avec 3 cartes.", play: playTrenteEtUn, aliases: ["trente", "31"], duration: "1 min" }),
  new Game({ name: "haute_carte", title: "Haute carte", category: "Cartes", description: "Chacun tire une carte, la plus haute gagne.", play: playHauteCarte, aliases: ["cartel_plus_haute"], duration: "30 s" }),
  new Game({ name: "carte_cachee", title: "Carte cachée", category: "Cartes", description: "Devine si la prochaine carte sera plus haute ou plus basse.", play: playCarteCachee, aliases: ["cachee"], duration: "30 s" }),
  new Game({ name: "somme_hypothese", title: "Moyenne", category: "Maths", description: "Trouve la moyenne d'une suite de nombres.", play: playSommeHypothese, aliases: ["moyenne"], duration: "1 min" }),
  new Game({ name: "multiple", title: "Multiple", category: "Maths", description: "Trouve un multiple d'un nombre donné.", play: playMultipleContext, aliases: ["multiples"], duration: "30 s" }),
  new Game({ name: "probabilite", title: "Probabilité", category: "Maths", description: "Réponds à une question de probabilité simple.", play: playTheorieProbabilite, aliases: ["probabilites"], duration: "30 s" }),
  new Game({ name: "capitale", title: "Capitale", category: "Quiz", description: "Trouve la capitale d'un pays.", play: playCapitale, aliases: ["capitales"], duration: "30 s" }),
  new Game({ name: "culture_express", title: "Culture express", category: "Quiz", description: "Question de culture générale rapide.", play: playCultureExpress, aliases: ["culture"], duration: "30 s" }),
  new Game({ name: "drapeau", title: "Drapeau", category: "Quiz", description: "Reconnais le pays d'après son drapeau.", play: playDrapeau, aliases: ["flags"], duration: "30 s" }),
];

for (const g of classicGames) gameRegistry.register(g);
