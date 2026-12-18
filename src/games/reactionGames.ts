import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, randomSample, sleep, waitReaction, waitText } from "./utils.js";

async function playTestReflexe(ctx: GameContext): Promise<void> {
  await ctx.send("⚡ **Test de réflexe**\nJe vais dire GO, clique sur 🟢 le plus vite possible !");
  await sleep(randomInt(2000, 4500), ctx.signal);
  const start = Date.now();
  const msg = await ctx.send("**GO !** 🟢");
  const res = await waitReaction(ctx, msg, ["🟢"], 10);
  if (res === "🟢") {
    const elapsed = ((Date.now() - start) / 1000).toFixed(3);
    await ctx.send(`⚡ **${elapsed}s** ! Impressionnant !`);
  } else {
    await ctx.send("😴 Trop lent ! (10s max)");
  }
}

async function playSimon(ctx: GameContext): Promise<void> {
  const sequence: string[] = [];
  await ctx.send(
    "🎹 **Simon**\nRépète la séquence de couleurs. Réagis avec la réaction correspondante : 🔴 🟡 🔵 🟢."
  );
  const colors = ["🔴", "🟡", "🔵", "🟢"];
  for (let turn = 0; turn < 10; turn++) {
    sequence.push(randomChoice(colors));
    const msg = await ctx.send(`Séquence (${turn + 1}) : ${sequence.join(" ")}`);
    for (const expected of sequence) {
      const res = await waitReaction(ctx, msg, colors, 20);
      if (res === null) {
        await ctx.send(`⏱️ Temps écoulé. Tu as tenu **${turn}** tours !`);
        return;
      }
      if (res !== expected) {
        await ctx.send(`❌ Mauvaise réaction ! Tu as tenu **${turn}** tours.`);
        return;
      }
    }
    await ctx.send(`✅ Tour ${turn + 1} validé !`);
  }
  await ctx.send("🏆 **Score parfait, 10 tours !** Incroyable mémoire.");
}

async function playVitesseFrappe(ctx: GameContext): Promise<void> {
  const words = [
    "banane", "ordinateur", "chat", "soleil", "mer", "maison",
    "arbre", "livre", "nuage", "montagne", "fleuve", "forêt",
  ];
  const word = randomChoice(words);
  await ctx.send(`⌨️ **Vitesse de frappe**\nTape le mot **\`${word}\`** le plus vite possible !`);
  const start = Date.now();
  const m = await waitText(ctx, 20);
  if (!m) {
    await ctx.send("⏱️ Trop lent !");
    return;
  }
  const elapsed = ((Date.now() - start) / 1000).toFixed(2);
  if (m.content.trim().toLowerCase() === word) {
    await ctx.send(`⚡ **${elapsed}s** — Parfait, mot bien tapé !`);
  } else {
    await ctx.send(`❌ Pas le bon mot (en ${elapsed}s).`);
  }
}

async function playRapideOui(ctx: GameContext): Promise<void> {
  const questions: [string, boolean][] = [
    ["Le ciel est-il bleu ?", true],
    ["Le feu est-il froid ?", false],
    ["L'eau gèle-t-elle à 0°C ?", true],
    ["Un chat miaule-t-il ?", true],
    ["Les poissons marchent-ils ?", false],
    ["Le soleil est-il une planète ?", false],
    ["2+2=4 ?", true],
    ["Une semaine a-t-elle 8 jours ?", false],
    ["Paris est-il en France ?", true],
    ["Les pingouins volent-ils ?", false],
  ];
  let score = 0;
  await ctx.send("⚡ **Rapide oui/non**\nRéponds `oui` ou `non` à 8 questions.");
  const sample = randomSample(questions, 8);
  for (let i = 0; i < sample.length; i++) {
    const [q, ans] = sample[i];
    await ctx.send(`**Q${i + 1}/8** : ${q}`);
    const m = await waitText(ctx, 15);
    if (!m) {
      await ctx.send(`⏱️ Temps écoulé. Score : ${score}/8.`);
      return;
    }
    const val = ["oui", "o", "yes", "true", "1", "vrai"].includes(m.content.trim().toLowerCase());
    if (val === ans) {
      score++;
      await ctx.send("✅");
    } else {
      await ctx.send("❌");
    }
  }
  await ctx.send(`🏁 Score final : **${score}/8** !`);
}

async function playSequenceMemoire(ctx: GameContext): Promise<void> {
  const seq = Array.from({ length: 5 }, () => randomInt(1, 9));
  await ctx.send(
    `🧠 **Séquence mémoire**\nMémorise : **${seq.join(" ")}**\nAttends 4 secondes puis renvoie la séquence (5 chiffres).`
  );
  await sleep(4000, ctx.signal);
  await ctx.send("Réponds maintenant !");
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const guess = m.content.trim().replace(/\s+/g, "");
  if (guess === seq.join("")) {
    await ctx.send("🎉 **Parfait, mémoire d'éléphant !**");
  } else {
    await ctx.send(`😅 La séquence était : ${seq.join(" ")}.`);
  }
}

const reactionGames = [
  new Game({ name: "test_reflexe", title: "Test de réflexe", category: "Réflexe", description: "Clique sur 🟢 dès que le bot dit GO.", play: playTestReflexe, aliases: ["reflexe", "reflex"], duration: "30 s" }),
  new Game({ name: "simon", title: "Simon", category: "Réflexe", description: "Répète la séquence de couleurs qui s'allonge.", play: playSimon, aliases: ["simon_dit"], duration: "2-3 min" }),
  new Game({ name: "vitesse_frappe", title: "Vitesse de frappe", category: "Réflexe", description: "Tape le mot affiché le plus vite possible.", play: playVitesseFrappe, aliases: ["frappe", "typing"], duration: "30 s" }),
  new Game({ name: "rapide_oui", title: "Rapide oui/non", category: "Réflexe", description: "Réponds vite à 8 affirmations oui/non.", play: playRapideOui, aliases: ["rapide", "oui_non"], duration: "1-2 min" }),
  new Game({ name: "sequence_memoire", title: "Séquence mémoire", category: "Réflexe", description: "Mémorise une séquence de chiffres et restitue-la.", play: playSequenceMemoire, aliases: ["memoire", "memory_seq"], duration: "1 min" }),
];

for (const g of reactionGames) gameRegistry.register(g);
