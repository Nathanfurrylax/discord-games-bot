import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, waitText } from "./utils.js";

const CARD_VALUES = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "V", "D", "R", "As"];
const CARD_SUITS = ["♠", "♥", "♦", "♣"];

type Card = [string, string];

function drawCard(): Card {
  return [randomChoice(CARD_VALUES), randomChoice(CARD_SUITS)];
}

function cardStr(card: Card): string {
  return `\`${card[0]}${card[1]}\``;
}

function handValue(hand: Card[]): number {
  let total = 0;
  let aces = 0;
  for (const [v] of hand) {
    if ("23456789".includes(v)) total += Number.parseInt(v, 10);
    else if (v === "10" || "VDR".includes(v)) total += 10;
    else {
      aces++;
      total += 11;
    }
  }
  while (total > 21 && aces > 0) {
    total -= 10;
    aces--;
  }
  return total;
}

async function playBlackjack(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🃏 **Blackjack**\nBut : approcher de 21 sans dépasser. " +
      "Envoie `carte` pour tirer, `rester` pour t'arrêter."
  );
  const player: Card[] = [drawCard(), drawCard()];
  const dealer: Card[] = [drawCard()];
  await ctx.send(
    `Toi : ${player.map(cardStr).join(" ")} = **${handValue(player)}**\n` +
      `Croupier : ${cardStr(dealer[0])} + ?`
  );
  while (true) {
    if (handValue(player) > 21) {
      await ctx.send("💥 **Dépassé !** Tu perds.");
      return;
    }
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const cmd = m.content.trim().toLowerCase();
    if (["carte", "tirer", "hit"].includes(cmd)) {
      player.push(drawCard());
      await ctx.send(`Toi : ${player.map(cardStr).join(" ")} = **${handValue(player)}**`);
    } else if (["rester", "stay", "stop"].includes(cmd)) {
      break;
    } else {
      await ctx.send("Envoie `carte` ou `rester`.");
    }
  }
  while (handValue(dealer) < 17) {
    dealer.push(drawCard());
  }
  await ctx.send(`Croupier : ${dealer.map(cardStr).join(" ")} = **${handValue(dealer)}**`);
  const p = handValue(player);
  const d = handValue(dealer);
  if (d > 21 || p > d) await ctx.send("🏆 Tu gagnes !");
  else if (p < d) await ctx.send("🤖 Le croupier gagne.");
  else await ctx.send("🤝 Égalité (push).");
}

async function playBatailleCartes(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🃏 **Bataille des cartes**\nChaque manche, on tire une carte. La plus forte gagne. " +
      "Rang : 2 < 3 < ... < 10 < V < D < R < As. Envoie `tirer` pour jouer."
  );
  const rank = Object.fromEntries(CARD_VALUES.map((v, i) => [v, i]));
  let pWins = 0;
  let bWins = 0;
  let rounds = 0;
  while (rounds < 5) {
    const m = await waitText(ctx, 30);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    if (m.content.trim().toLowerCase() !== "tirer") {
      await ctx.send("Envoie `tirer` pour jouer une manche.");
      continue;
    }
    rounds++;
    const p = drawCard();
    const b = drawCard();
    await ctx.send(`Toi : ${cardStr(p)} | Bot : ${cardStr(b)}`);
    if (rank[p[0]] > rank[b[0]]) {
      pWins++;
      await ctx.send("➡️ Point pour toi !");
    } else if (rank[b[0]] > rank[p[0]]) {
      bWins++;
      await ctx.send("➡️ Point pour moi !");
    } else {
      await ctx.send("➡️ Égalité, personne ne marque.");
    }
  }
  await ctx.send(`Final : **Toi ${pWins}** — **Bot ${bWins}**`);
  if (pWins > bWins) await ctx.send("🏆 Tu gagnes la bataille !");
  else if (bWins > pWins) await ctx.send("🤖 Je gagne la bataille !");
  else await ctx.send("🤝 Égalité générale !");
}

async function playSirocco(ctx: GameContext): Promise<void> {
  await ctx.send(
    "🌪️ **Sirocco** (simplifié)\nUn jeu de cartes d'ambiance où chaque joueur pose " +
      "une carte de valeur supérieure. Le bot joue contre toi.\n" +
      "Envoie `joue` quand tu veux jouer ta carte."
  );
  const myHand = Array.from({ length: 5 }, drawCard);
  const botHand = Array.from({ length: 5 }, drawCard);
  await ctx.send(`Ta main : ${myHand.map(cardStr).join(" ")}`);
  const m = await waitText(ctx, 30);
  if (!m || m.content.trim().toLowerCase() !== "joue") {
    await ctx.send("⏱️ Abandon.");
    return;
  }
  const rank = Object.fromEntries(CARD_VALUES.map((v, i) => [v, i]));
  myHand.sort((a, b) => rank[a[0]] - rank[b[0]]);
  const played = myHand.pop()!;
  await ctx.send(`Tu poses ${cardStr(played)}.`);
  botHand.sort((a, b) => rank[a[0]] - rank[b[0]]);
  const botPlay = botHand.pop()!;
  await ctx.send(`Je pose ${cardStr(botPlay)}.`);
  if (rank[played[0]] > rank[botPlay[0]]) {
    await ctx.send("🏆 Ta carte est la plus forte : tu prends le point !");
  } else if (rank[botPlay[0]] > rank[played[0]]) {
    await ctx.send("🤖 Ma carte est plus forte : point pour moi.");
  } else {
    await ctx.send("🤝 Égalité, la pile est partagée.");
  }
}

const cardGames = [
  new Game({
    name: "blackjack",
    title: "Blackjack",
    category: "Cartes",
    description: "Approche de 21 sans dépasser contre le croupier.",
    play: playBlackjack,
    aliases: ["21", "bj", "black_jack"],
    duration: "2-3 min",
  }),
  new Game({
    name: "bataille_cartes",
    title: "Bataille des cartes",
    category: "Cartes",
    description: "5 manches, la carte la plus forte gagne le point.",
    play: playBatailleCartes,
    aliases: ["bataille_carte", "war"],
    duration: "1 min",
  }),
  new Game({
    name: "sirocco",
    title: "Sirocco",
    category: "Cartes",
    description: "Jeu de cartes d'ambiance contre le bot.",
    play: playSirocco,
    aliases: ["siroco"],
    duration: "1 min",
  }),
];

for (const g of cardGames) gameRegistry.register(g);
