import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, waitText } from "./utils.js";

async function playCalculMental(ctx: GameContext): Promise<void> {
  let a = randomInt(12, 99);
  let b = randomInt(12, 99);
  const op = randomChoice(["+", "-", "×"]);
  let answer = 0;
  let text = "";
  if (op === "+") {
    answer = a + b;
    text = `${a} + ${b}`;
  } else if (op === "-") {
    if (a < b) [a, b] = [b, a];
    answer = a - b;
    text = `${a} - ${b}`;
  } else {
    b = randomInt(2, 12);
    answer = a * b;
    text = `${a} × ${b}`;
  }
  await ctx.send(`🧮 **Calcul mental**\nCombien font **${text}** ?`);
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. La réponse était **${answer}**.`);
    return;
  }
  const user = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(user)) {
    await ctx.send("❌ Envoie un nombre.");
    return;
  }
  if (user === answer) await ctx.send("🎉 Exactement, bravo !");
  else await ctx.send(`❌ Raté. La réponse était **${answer}**.`);
}

async function playSequence(ctx: GameContext): Promise<void> {
  const start = randomInt(1, 20);
  const r = randomInt(2, 7);
  const seq = Array.from({ length: 5 }, (_, i) => start + i * r);
  const missingIdx = randomInt(1, 3);
  const shown = seq.map((x, idx) => (idx === missingIdx ? "?" : String(x)));
  await ctx.send(
    `🔢 **Suite logique**\nTrouve le nombre manquant : ${shown.join(", ")}\nEnvoie ta réponse.`
  );
  const m = await waitText(ctx, 60);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. Le nombre manquant était **${seq[missingIdx]}**.`);
    return;
  }
  const user = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(user)) {
    await ctx.send("❌ Envoie un nombre.");
    return;
  }
  if (user === seq[missingIdx]) await ctx.send("✅ Parfait, la suite est correcte !");
  else await ctx.send(`❌ Le nombre manquant était **${seq[missingIdx]}**.`);
}

async function playOperationsRapides(ctx: GameContext): Promise<void> {
  let score = 0;
  await ctx.send(
    "⚡ **Opérations rapides**\n10 questions, réponds le plus vite possible !\nEnvoie le nombre de chaque opération."
  );
  for (let i = 0; i < 10; i++) {
    let a = randomInt(5, 50);
    let b = randomInt(5, 50);
    const op = randomChoice(["+", "-"]);
    let answer = 0;
    let text = "";
    if (op === "+") {
      answer = a + b;
      text = `${a} + ${b}`;
    } else {
      if (a < b) [a, b] = [b, a];
      answer = a - b;
      text = `${a} - ${b}`;
    }
    await ctx.send(`**Q${i + 1}/10** : ${text} = ?`);
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const user = Number.parseInt(m.content.trim(), 10);
    if (user === answer) {
      score++;
      await ctx.send("✅");
    } else if (Number.isNaN(user)) {
      await ctx.send("❌ Envoie un nombre.");
    } else {
      await ctx.send(`❌ (${answer})`);
    }
  }
  await ctx.send(`🏁 Score final : **${score}/10** !`);
}

const mathGames = [
  new Game({ name: "calcul_mental", title: "Calcul mental", category: "Maths", description: "Résous une opération mentale au hasard.", play: playCalculMental, aliases: ["calcul"], duration: "1 min" }),
  new Game({ name: "suite_logique", title: "Suite logique", category: "Maths", description: "Trouve le nombre manquant dans une suite arithmétique.", play: playSequence, aliases: ["suite", "sequence"], duration: "1 min" }),
  new Game({ name: "operations_rapides", title: "Opérations rapides", category: "Maths", description: "10 opérations à résoudre rapidement.", play: playOperationsRapides, aliases: ["rapide_maths", "operations"], duration: "2-3 min" }),
];

for (const g of mathGames) gameRegistry.register(g);
