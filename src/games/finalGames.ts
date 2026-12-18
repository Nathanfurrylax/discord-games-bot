import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, waitText } from "./utils.js";

async function playAlphabet(ctx: GameContext): Promise<void> {
  const letter = randomChoice("ABCDEFGHIJKLMNOPQRSTUVWXY".split(""));
  await ctx.send(`🔤 **Alphabet**\nQuelle lettre vient juste après **${letter}** ?\nEnvoie la lettre.`);
  const nxt = String.fromCharCode(letter.charCodeAt(0) + 1);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. La réponse était ${nxt}.`);
    return;
  }
  if (m.content.trim().toUpperCase() === nxt) await ctx.send("✅ Exact !");
  else await ctx.send(`❌ La réponse était ${nxt}.`);
}

async function playCountdown(ctx: GameContext): Promise<void> {
  const start = randomInt(8, 15);
  await ctx.send(
    `⏳ **Compte à rebours**\nRécite le compte à rebours de ${start} à 0 aussi vite que possible.\n` +
      "Envoie la séquence entière. (Ex : 5 4 3 2 1 0)"
  );
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const nums = m.content.split(/\s+/).filter((x) => /^\d+$/.test(x)).map((x) => Number.parseInt(x, 10));
  const expected = Array.from({ length: start + 1 }, (_, i) => start - i);
  const ok = nums.length === expected.length && nums.every((v, i) => v === expected[i]);
  if (ok) await ctx.send(`🎉 Parfait, ${start}→0 correct !`);
  else await ctx.send(`😅 La bonne séquence était ${expected.join(" ")}.`);
}

async function playPfcAuDe(ctx: GameContext): Promise<void> {
  const choices = ["pierre", "feuille", "ciseaux"];
  await ctx.send("🎲 **PFC au dé**\nLance le dé : 1-2 pierre, 3-4 feuille, 5-6 ciseaux. Le bot fait pareil.");
  const d1 = randomInt(1, 6);
  const d2 = randomInt(1, 6);
  const p = choices[Math.floor((d1 - 1) / 2)];
  const b = choices[Math.floor((d2 - 1) / 2)];
  await ctx.send(`Toi : \`${d1}\` → ${p} | Moi : \`${d2}\` → ${b}`);
  const beats: Record<string, string> = { pierre: "ciseaux", feuille: "pierre", ciseaux: "feuille" };
  if (p === b) await ctx.send("🤝 Égalité.");
  else if (beats[p] === b) await ctx.send("🏆 Tu gagnes !");
  else await ctx.send("🤖 Je gagne.");
}

async function playPhraseImpossible(ctx: GameContext): Promise<void> {
  await ctx.send(
    "✍️ **Phrase impossible**\nEnvoie une phrase contenant les mots `banane` et `vaisseau spatial`.\nUn seul essai, sois créatif !"
  );
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const phrase = m.content.trim().toLowerCase();
  if (phrase.includes("banane") && phrase.includes("vaisseau")) {
    await ctx.send("🎉 Mots trouvés ! Phrase excellente.");
  } else {
    await ctx.send("ℹ️ Il faut inclure `banane` et `vaisseau spatial`. Réessaie !");
  }
}

async function playMotInterdit(ctx: GameContext): Promise<void> {
  const interdit = randomChoice(["oui", "non", "peut-être", "parce que"]);
  await ctx.send(
    `🚫 **Mot interdit**\nLe mot à éviter est **\`${interdit}\`**.\n` +
      "Réponds à ma question sans dire ce mot. Envoie `?` pour recevoir une question."
  );
  const questions = [
    "Quel est ton plat préféré ?",
    "Où aimerais-tu voyager ?",
    "Quel est ton film préféré ?",
    "Que fais-tu ce week-end ?",
    "Quel est ton animal préféré ?",
    "Qu'aimerais-tu apprendre ?",
  ];
  const q = randomChoice(questions);
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  await ctx.send(`Question : ${q}`);
  const m2 = await waitText(ctx, 45);
  if (!m2) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  if (m2.content.trim().toLowerCase().includes(interdit)) {
    await ctx.send(`❌ Tu as dit « ${interdit} » ! Le mot interdit t'a piégé.`);
  } else {
    await ctx.send("✅ Bravo, tu as évité le mot interdit !");
  }
}

async function playSherlock(ctx: GameContext): Promise<void> {
  const suspects = ["Mme La Source", "M. Le Vent", "Mme La Lune", "M. L'Ombre"];
  const room = randomChoice(["la cuisine", "le salon", "la bibliothèque", "le jardin"]);
  const weapon = randomChoice(["le chandelier", "la corde", "le couteau", "la statuette"]);
  const culprit = randomChoice(suspects);
  await ctx.send(
    `🔍 **Sherlock**\nUn mystère ! Le meurtre a eu lieu dans **${room}** avec **${weapon}**.\n` +
      `Qui est le coupable ? Choisis : ${suspects.join(", ")}.\nEnvoie ton choix.`
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. Le coupable était ${culprit}.`);
    return;
  }
  const key = culprit.split(" ").pop()?.toLowerCase() ?? culprit.toLowerCase();
  if (m.content.trim().toLowerCase().includes(key)) {
    await ctx.send(`🎉 Élémentaire ! ${culprit} est bien le coupable, tout concorde.`);
  } else {
    await ctx.send(`🔔 Fausse piste ! L'enquête révèle que c'était ${culprit}.`);
  }
}

const finalGames = [
  new Game({ name: "alphabet", title: "Alphabet", category: "Mots", description: "Quelle lettre vient après celle affichée ?", play: playAlphabet, aliases: ["lettre_suivante"], duration: "30 s" }),
  new Game({ name: "countdown", title: "Compte à rebours", category: "Maths", description: "Récite la séquence de N à 0 rapidement.", play: playCountdown, aliases: ["compte_rebours"], duration: "1 min" }),
  new Game({ name: "pfc_au_de", title: "PFC au dé", category: "Dés", description: "Pierre-feuille-ciseaux résolu par un lancer de dé.", play: playPfcAuDe, aliases: ["pfcde"], duration: "30 s" }),
  new Game({ name: "phrase_impossible", title: "Phrase impossible", category: "Mots", description: "Compose une phrase avec des mots imposés.", play: playPhraseImpossible, aliases: ["phrase"], duration: "1 min" }),
  new Game({ name: "mot_interdit", title: "Mot interdit", category: "Mots", description: "Réponds sans prononcer le mot interdit.", play: playMotInterdit, aliases: ["interdit"], duration: "1 min" }),
  new Game({ name: "sherlock", title: "Sherlock", category: "Fête", description: "Résous un petit mystère en désignant le coupable.", play: playSherlock, aliases: ["mystere_sherlock"], duration: "1 min" }),
];

for (const g of finalGames) gameRegistry.register(g);
