import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, randomSample, waitText } from "./utils.js";

const COLORS = ["🔴", "🟡", "🔵", "🟢", "🟣", "🟠"];
const COLOR_NAMES = ["rouge", "jaune", "bleu", "vert", "violet", "orange"];

async function playMastermind(ctx: GameContext): Promise<void> {
  const code = Array.from({ length: 4 }, () => randomChoice(COLORS));
  await ctx.send(
    "🧠 **Mastermind**\nJe cache une combinaison de 4 couleurs parmi : " +
      `${COLORS.join(" ")}\n` +
      "Envoie `rouge jaune bleu vert` (une couleur par mot, ordre = indice).\n" +
      "Réponse : ✅ = bonne couleur bien placée, ⚪ = bonne couleur mal placée."
  );
  let attempt = 0;
  while (attempt < 10) {
    const m = await waitText(ctx, 60);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé. La combinaison était : " + code.join(" "));
      return;
    }
    const guessTokens: string[] = [];
    for (const word of m.content.toLowerCase().split(/\s+/)) {
      const idx = COLOR_NAMES.findIndex((name) => name.startsWith(word.trim()));
      if (idx !== -1) guessTokens.push(COLORS[idx]);
    }
    if (guessTokens.length !== 4) {
      await ctx.send("❌ Envoie 4 couleurs (ex : `rouge jaune bleu vert`).");
      continue;
    }
    let correct = 0;
    const remCode: string[] = [];
    const remGuess: string[] = [];
    for (let i = 0; i < 4; i++) {
      if (code[i] === guessTokens[i]) correct++;
      else {
        remCode.push(code[i]);
        remGuess.push(guessTokens[i]);
      }
    }
    let wrongPlace = 0;
    for (const c of new Set(remGuess)) {
      const inCode = remCode.filter((x) => x === c).length;
      const inGuess = remGuess.filter((x) => x === c).length;
      wrongPlace += Math.min(inCode, inGuess);
    }
    await ctx.send(
      `${attempt + 1}/10 : ${guessTokens.join(" ")} → ${"✅".repeat(correct)}${"⚪".repeat(wrongPlace)}`
    );
    if (correct === 4) {
      await ctx.send("🎉 **Combinaison trouvée !** Tu es un génie.");
      return;
    }
    attempt++;
  }
  await ctx.send("😵 Plus de tentatives. La combinaison était : " + code.join(" "));
}

async function playPlusMoins(ctx: GameContext): Promise<void> {
  const secret = randomInt(1, 100);
  await ctx.send("🔢 **Plus / Moins**\nJ'ai choisi un nombre entre 1 et 100. Envoie ta proposition.");
  let attempt = 0;
  while (attempt < 10) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const val = Number.parseInt(m.content.trim(), 10);
    if (Number.isNaN(val)) {
      await ctx.send("❌ Envoie un nombre.");
      continue;
    }
    if (val > secret) await ctx.send(`⬇️ **${val}** est trop grand !`);
    else if (val < secret) await ctx.send(`⬆️ **${val}** est trop petit !`);
    else {
      await ctx.send(`🎉 **Bravo, c'était ${secret}** en ${attempt + 1} essai(s) !`);
      return;
    }
    attempt++;
  }
  await ctx.send(`😅 Tu n'as pas trouvé. C'était **${secret}**.`);
}

async function playNombreMystere(ctx: GameContext): Promise<void> {
  const secret = randomSample("0123456789".split(""), 4).join("");
  await ctx.send(
    "🕵️ **Nombre mystère**\nUn nombre de 4 chiffres distincts est caché.\n" +
      "Bulls (B) = chiffre correct et bien placé, Cows (C) = chiffre correct mal placé.\n" +
      "Envoie `1234` par exemple."
  );
  let attempt = 0;
  while (attempt < 10) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send(`⏱️ Temps écoulé. Le nombre était : ${secret}`);
      return;
    }
    const guess = m.content.trim();
    if (guess.length !== 4 || !/^\d{4}$/.test(guess) || new Set(guess).size !== 4) {
      await ctx.send("❌ Envoie 4 chiffres distincts.");
      continue;
    }
    let bulls = 0;
    let cows = 0;
    for (let i = 0; i < 4; i++) {
      if (secret[i] === guess[i]) bulls++;
      else if (secret.includes(guess[i])) cows++;
    }
    await ctx.send(`${attempt + 1}/10 : \`${guess}\` → **${bulls}B ${cows}C**`);
    if (bulls === 4) {
      await ctx.send(`🎉 **Trouvé : \`${secret}\`** en ${attempt + 1} essais !`);
      return;
    }
    attempt++;
  }
  await ctx.send(`😅 Perdu. Le nombre était \`${secret}\`.`);
}

async function playJustePrix(ctx: GameContext): Promise<void> {
  const price = randomInt(100, 1000);
  await ctx.send(
    "💰 **Le Juste Prix**\nUn article coûte entre 100 et 1000 €. Devine son prix exact ! Envoie un montant."
  );
  let attempt = 0;
  while (attempt < 7) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const val = Number.parseInt(m.content.trim(), 10);
    if (Number.isNaN(val)) {
      await ctx.send("❌ Envoie un montant en euros.");
      continue;
    }
    if (val > price) await ctx.send(`🔻 **${val} €**, c'est trop cher !`);
    else if (val < price) await ctx.send(`🔺 **${val} €**, c'est pas assez !`);
    else {
      await ctx.send(`🎉 **Exactement ${price} € !** Tu gagnes l'article !`);
      return;
    }
    attempt++;
  }
  await ctx.send(`😅 Le juste prix était **${price} €**.`);
}

const guessingGames = [
  new Game({
    name: "mastermind",
    title: "Mastermind",
    category: "Devinettes",
    description: "Retrouve une combinaison de 4 couleurs en 10 essais.",
    play: playMastermind,
    aliases: ["master_mind", "couleurs"],
    duration: "3-5 min",
  }),
  new Game({
    name: "plus_moins",
    title: "Plus / Moins",
    category: "Devinettes",
    description: "Devine le nombre secret entre 1 et 100.",
    play: playPlusMoins,
    aliases: ["plusmoins", "higher_lower_num"],
    duration: "1-2 min",
  }),
  new Game({
    name: "nombre_mystere",
    title: "Nombre mystère",
    category: "Devinettes",
    description: "Devine un nombre de 4 chiffres distincts (Bulls & Cows).",
    play: playNombreMystere,
    aliases: ["bulls_cows", "mystere"],
    duration: "2-3 min",
  }),
  new Game({
    name: "juste_prix",
    title: "Le Juste Prix",
    category: "Devinettes",
    description: "Devine le prix exact d'un article entre 100 et 1000€.",
    play: playJustePrix,
    aliases: ["justeprix", "just_price"],
    duration: "1-2 min",
  }),
];

for (const g of guessingGames) gameRegistry.register(g);
