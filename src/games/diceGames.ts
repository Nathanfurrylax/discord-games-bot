import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomInt, waitText } from "./utils.js";

function countVal(dice: number[], val: number): number {
  return dice.filter((x) => x === val).length;
}

const CATEGORIES: Record<string, [string, (d: number[]) => number]> = {
  "1": ["Un", (d) => d.filter((x) => x === 1).reduce((a, b) => a + b, 0)],
  "2": ["Deux", (d) => d.filter((x) => x === 2).reduce((a, b) => a + b, 0)],
  "3": ["Trois", (d) => d.filter((x) => x === 3).reduce((a, b) => a + b, 0)],
  "4": ["Quatre", (d) => d.filter((x) => x === 4).reduce((a, b) => a + b, 0)],
  "5": ["Cinq", (d) => d.filter((x) => x === 5).reduce((a, b) => a + b, 0)],
  "6": ["Six", (d) => d.filter((x) => x === 6).reduce((a, b) => a + b, 0)],
  m: ["Minimale", (d) => [...d].sort((a, b) => a - b).slice(0, 3).reduce((a, b) => a + b, 0)],
  M: ["Maximale", (d) => [...d].sort((a, b) => a - b).slice(-3).reduce((a, b) => a + b, 0)],
  p: ["Paire", (d) => Math.max(0, ...[...new Set(d)].filter((x) => countVal(d, x) >= 2)) * 2],
  f: ["Full", (d) => (new Set(d).size === 2 && [2, 3].includes(countVal(d, d[0])) ? 25 : 0)],
  c: ["Carré", (d) => ([...new Set(d)].some((x) => countVal(d, x) >= 4) ? 40 : 0)],
  y: ["Yam's", (d) => (new Set(d).size === 1 ? 50 : 0)],
};

function diceStr(dice: number[]): string {
  return dice.map((d) => `\`${d}\``).join(" ");
}

function yamBestCategory(dice: number[], used: Set<string>): string | null {
  let best = -1;
  let bestKey: string | null = null;
  for (const [key, [, fn]] of Object.entries(CATEGORIES)) {
    if (used.has(key)) continue;
    const score = fn(dice);
    if (score > best) {
      best = score;
      bestKey = key;
    }
  }
  return bestKey;
}

async function playYam(ctx: GameContext): Promise<void> {
  const used = new Set<string>();
  let pScore = 0;
  let bScore = 0;
  await ctx.send(
    "🎲 **Yam's** (Yahtzee) — toi contre le bot !\n" +
      "À chaque tour, tu lances 5 dés (deux relances possibles), puis tu choisis une catégorie.\n" +
      "Catégories : `1`-`6` (sommes), `m` minimale, `M` maximale, `p` paire, " +
      "`f` full (25), `c` carré (40), `y` yam's (50).\n" +
      "Envoie `relance 1 3` pour relancer les dés 1 et 3, ou `garde` pour garder puis `categorie <lettre>`."
  );

  for (let turn = 0; turn < 9; turn++) {
    const dice = Array.from({ length: 5 }, () => randomInt(1, 6));
    await ctx.send(
      `▫️ Tour ${turn + 1}/9 — **Tes dés** : ${diceStr(dice)}\nEnvoie \`relance ...\` (numéros) ou \`garde\`.`
    );
    for (let roll = 0; roll < 2; roll++) {
      const m = await waitText(ctx, 45);
      if (!m) {
        await ctx.send("⏱️ Temps écoulé.");
        return;
      }
      const content = m.content.trim().toLowerCase();
      if (content.startsWith("relance")) {
        const idxs = content.split(/\s+/).slice(1).map((x) => Number.parseInt(x, 10) - 1);
        for (const i of idxs) {
          if (!Number.isNaN(i) && i >= 0 && i < 5) {
            dice[i] = randomInt(1, 6);
          }
        }
        await ctx.send(`🎲 Nouveaux dés : ${diceStr(dice)}`);
      } else if (content === "garde") {
        break;
      } else {
        await ctx.send("Envoie `relance 1 2 ...` ou `garde`.");
      }
    }

    await ctx.send(
      `Choisis une catégorie pour ${diceStr(dice)} :\n` +
        "Scores possibles → " +
        Object.entries(CATEGORIES)
          .filter(([k]) => !used.has(k))
          .map(([k, [name]]) => `\`${k}\`=${name}`)
          .join(", ")
    );

    let chosenKey = "";
    while (true) {
      const m = await waitText(ctx, 45);
      if (!m) {
        await ctx.send("⏱️ Temps écoulé.");
        return;
      }
      const raw = m.content.trim().replace(/^categorie\s+/i, "");
      const key = raw in CATEGORIES ? raw : raw.toLowerCase();
      if (!(key in CATEGORIES) || used.has(key)) {
        await ctx.send("❌ Catégorie invalide ou déjà utilisée.");
        continue;
      }
      chosenKey = key;
      break;
    }

    const [catName, fn] = CATEGORIES[chosenKey];
    const score = fn(dice);
    used.add(chosenKey);
    pScore += score;
    await ctx.send(`✅ Catégorie **${catName}** : +${score} → total **${pScore}**`);

    const bdice = Array.from({ length: 5 }, () => randomInt(1, 6));
    const bk = yamBestCategory(bdice, used);
    let bPoints = 0;
    if (bk) {
      bPoints = CATEGORIES[bk][1](bdice);
      bScore += bPoints;
      used.add(bk);
    }
    await ctx.send(
      `🤖 Mes dés : ${diceStr(bdice)} → catégorie \`${bk ?? "-"}\` (+${bPoints}) → total **${bScore}**`
    );
  }

  if (pScore > bScore) await ctx.send(`🏆 **Tu gagnes ${pScore} contre ${bScore} !**`);
  else if (bScore > pScore) await ctx.send(`🤖 Je gagne ${bScore} contre ${pScore} !`);
  else await ctx.send(`🤝 Égalité à ${pScore} !`);
}

async function play421(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🎲 **421** — But : faire 4-2-1 (ou le meilleur point).\n" +
      "Tu as 3 lancers. Envoie `lancer` pour lancer, puis un chiffre pour garder un dé " +
      "(ex : `reposer 4`). Objectif : 421 > 111 > 611 > 511 > ..."
  );
  let keep: number[] = [];
  let dice: number[] = [];
  for (let attempt = 0; attempt < 3; attempt++) {
    if (attempt === 0) {
      await ctx.send("🔄 `lancer` pour lancer tes dés.");
      const m = await waitText(ctx, 45);
      if (!m || !m.content.toLowerCase().includes("lancer")) {
        await ctx.send("⏱️ Abandon.");
        return;
      }
    } else {
      await ctx.send("Envoie `lancer` pour relancer les dés non gardés.");
      const m = await waitText(ctx, 45);
      if (!m) {
        await ctx.send("⏱️ Temps écoulé.");
        return;
      }
    }
    dice = [...keep, ...Array.from({ length: 3 - keep.length }, () => randomInt(1, 6))];
    await ctx.send("🎲 Tes dés : " + diceStr(dice));
    if (attempt < 2) {
      await ctx.send("Pour garder un dé : `reposer 6` (par ex), sinon envoie `ok`.");
      const m = await waitText(ctx, 30);
      if (m && m.content.trim().toLowerCase().startsWith("reposer")) {
        const v = Number.parseInt(m.content.split(/\s+/)[1] ?? "", 10);
        if (!Number.isNaN(v) && v >= 1 && v <= 6) keep = [v];
      }
    }
  }
  const sorted = [...dice].sort((a, b) => a - b);
  if (sorted[0] === 1 && sorted[1] === 2 && sorted[2] === 4) {
    await ctx.send("🎉 **421 parfait !** Tu gagnes le point.");
  } else if (dice.reduce((a, b) => a + b, 0) >= 12) {
    await ctx.send("😎 Gros score, tu gagnes ce tour !");
  } else {
    await ctx.send("😅 Score moyen. Le bot prend le point cette fois.");
  }
}

function pokerDiceScore(dice: number[]): [number, string] {
  const counts = [...new Set(dice)]
    .map((x) => countVal(dice, x))
    .sort((a, b) => b - a);
  if (counts[0] === 5) return [6, "Yam's"];
  if (counts[0] === 4) return [5, "Carré"];
  if (counts[0] === 3 && counts[1] === 2) return [4, "Full"];
  if (counts[0] === 3) return [3, "Brelan"];
  if (counts[0] === 2 && counts.length === 3) return [2, "Deux paires"];
  if (counts[0] === 2) return [1, "Paire"];
  return [0, "Rien"];
}

async function playPokerDes(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🎰 **Poker aux dés**\nLance 5 dés et tente le meilleur tirage. " +
      "Tu peux relancer une fois. Le bot fait pareil.\n" +
      "Ordre : Rien < Paire < 2 paires < Brelan < Full < Carré < Yam's."
  );
  let dice = Array.from({ length: 5 }, () => randomInt(1, 6));
  await ctx.send("🎲 Tes dés : " + diceStr(dice));
  await ctx.send("Envoie `relance` pour relancer, ou `garde` pour garder.");
  const m = await waitText(ctx, 30);
  if (m && m.content.trim().toLowerCase() === "relance") {
    await ctx.send("Quels dés veux-tu garder ? Envoie `garde 1 3 5` (numéros) ou `garde` pour tout relancer.");
    const m2 = await waitText(ctx, 30);
    const idxKeep: number[] = [];
    if (m2 && m2.content.trim().toLowerCase().startsWith("garde")) {
      for (const part of m2.content.split(/\s+/).slice(1)) {
        const i = Number.parseInt(part, 10) - 1;
        if (!Number.isNaN(i) && i >= 0 && i < 5) idxKeep.push(i);
      }
    }
    const keep = idxKeep.map((i) => dice[i]);
    dice = [...keep, ...Array.from({ length: 5 - keep.length }, () => randomInt(1, 6))];
    await ctx.send("🎲 Nouveaux dés : " + diceStr(dice));
  }
  const ps = pokerDiceScore(dice);
  const bdice = Array.from({ length: 5 }, () => randomInt(1, 6));
  const bs = pokerDiceScore(bdice);
  await ctx.send(
    `🤖 Mes dés : ${diceStr(bdice)} → **${bs[1]}**\nToi : **${ps[1]}**`
  );
  if (ps[0] > bs[0]) await ctx.send("🏆 Tu gagnes !");
  else if (bs[0] > ps[0]) await ctx.send("🤖 Je gagne !");
  else await ctx.send("🤝 Égalité !");
}

async function playGrandPetit(ctx: GameContext): Promise<void> {
  const target = randomInt(1, 6);
  await ctx.send(
    `🎲 **Grand-Petit**\nLe dé est lancé... c'est un **${target}**.\n` +
      "Parier : `plus` (prochain dé > cible), `moins` (<), `egal` (=)."
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const bet = m.content.trim().toLowerCase();
  const roll = randomInt(1, 6);
  await ctx.send(`🎲 Le dé suivant : **${roll}**`);
  if (bet === "plus" || bet === "moins" || bet === "egal") {
    if (bet === "plus" && roll > target) await ctx.send("🏆 Gagné ! Le dé est plus grand.");
    else if (bet === "moins" && roll < target) await ctx.send("🏆 Gagné ! Le dé est plus petit.");
    else if (bet === "egal" && roll === target) await ctx.send("🏆 Gagné ! Égalité parfaite.");
    else await ctx.send("❌ Perdu, le bot remporte la mise.");
  } else {
    await ctx.send("❌ Choisis `plus`, `moins` ou `egal`.");
  }
}

async function playCrape(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🎲 **Crape** — jeu de dés d'ambiance.\n" +
      "Chaque joueur lance 4 dés ; le meilleur score (paire la plus haute, puis dés restants) gagne."
  );
  const dice = Array.from({ length: 4 }, () => randomInt(1, 6)).sort((a, b) => b - a);
  await ctx.send("🎲 Tes dés : " + diceStr(dice));
  const bestPair = Math.max(0, ...[...new Set(dice)].filter((x) => countVal(dice, x) >= 2));
  let score = 0;
  if (bestPair) {
    const rest = dice.filter((d) => d !== bestPair).sort((a, b) => b - a);
    await ctx.send(`Paire de **${bestPair}**, restants [${rest.join(", ")}].`);
    score = bestPair * 100 + (rest[0] ?? 0) * 10 + (rest[1] ?? 0);
  } else {
    score = dice.reduce((a, b) => a + b, 0);
    await ctx.send("Pas de paire, total simple.");
  }

  const botDice = Array.from({ length: 4 }, () => randomInt(1, 6)).sort((a, b) => b - a);
  const bPair = Math.max(0, ...[...new Set(botDice)].filter((x) => countVal(botDice, x) >= 2));
  let bScore = 0;
  if (bPair) {
    const brest = botDice.filter((d) => d !== bPair).sort((a, b) => b - a);
    bScore = bPair * 100 + (brest[0] ?? 0) * 10 + (brest[1] ?? 0);
  } else {
    bScore = botDice.reduce((a, b) => a + b, 0);
  }
  await ctx.send(`🤖 Mes dés : ${diceStr(botDice)} (score ${bScore})`);
  if (score > bScore) await ctx.send("🏆 Tu gagnes !");
  else if (bScore > score) await ctx.send("🤖 Je gagne !");
  else await ctx.send("🤝 Égalité !");
}

const diceGames = [
  new Game({
    name: "yam",
    title: "Yam's (Yahtzee)",
    category: "Dés",
    description: "Yam's contre le bot : 9 tours, catégories classiques.",
    play: playYam,
    aliases: ["yahtzee", "yams", "yam_"],
    duration: "4-5 min",
  }),
  new Game({
    name: "421",
    title: "421",
    category: "Dés",
    description: "Tentez le 4-2-1 en 3 lancers de dés.",
    play: play421,
    aliases: ["4_2_1"],
    duration: "1-2 min",
  }),
  new Game({
    name: "poker_des",
    title: "Poker aux dés",
    category: "Dés",
    description: "Lancez 5 dés, gardez les meilleurs, visez le yam's.",
    play: playPokerDes,
    aliases: ["pokerdice", "poker_des"],
    duration: "1-2 min",
  }),
  new Game({
    name: "grand_petit",
    title: "Grand-Petit",
    category: "Dés",
    description: "Pariez si le prochain dé sera plus grand, plus petit ou égal.",
    play: playGrandPetit,
    aliases: ["high_low", "grand_petit"],
    duration: "30 s",
  }),
  new Game({
    name: "crape",
    title: "Crape",
    category: "Dés",
    description: "Jeu de dés d'ambiance : meilleure paire en 4 dés gagne.",
    play: playCrape,
    aliases: ["crapes"],
    duration: "1 min",
  }),
];

for (const g of diceGames) gameRegistry.register(g);
