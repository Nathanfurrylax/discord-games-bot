import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, waitText } from "./utils.js";

const RPS_EMOJI: Record<string, string> = { pierre: "🪨", feuille: "📄", ciseaux: "✂️" };
const RPS_BEATS: Record<string, string> = { pierre: "ciseaux", feuille: "pierre", ciseaux: "feuille" };

async function playPfc(ctx: GameContext): Promise<void> {
  await ctx.send("🪨📄✂️ **Pierre-Feuille-Ciseaux**\nEnvoie `pierre`, `feuille` ou `ciseaux`.");
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  let choice = m.content.trim().toLowerCase();
  if (choice === "ciseau") choice = "ciseaux";
  if (!(choice in RPS_BEATS)) {
    await ctx.send("❌ Envoie `pierre`, `feuille` ou `ciseaux`.");
    return;
  }
  const bot = randomChoice(["pierre", "feuille", "ciseaux"]);
  await ctx.send(`Toi : ${RPS_EMOJI[choice]} vs Moi : ${RPS_EMOJI[bot]}`);
  if (choice === bot) await ctx.send("🤝 Égalité !");
  else if (RPS_BEATS[choice] === bot) await ctx.send("🏆 Tu gagnes !");
  else await ctx.send("🤖 Je gagne !");
}

async function playPileOuFace(ctx: GameContext): Promise<void> {
  await ctx.send("🪙 **Pile ou face** ? Envoie `pile` ou `face`.");
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const bet = m.content.trim().toLowerCase();
  const result = randomChoice(["pile", "face"]);
  await ctx.send(`🪙 La pièce retombe sur **${result}** !`);
  if (bet === "pile" || bet === "face") {
    await ctx.send(bet === result ? "🎉 Tu as vu juste !" : "😅 Raté !");
  } else {
    await ctx.send("❌ Envoie `pile` ou `face`.");
  }
}

async function playLanceDes(ctx: GameContext): Promise<void> {
  const n = randomInt(1, 6);
  await ctx.send(`🎲 Le dé s'arrête sur **${n}** !`);
  if (n === 6) await ctx.send("🔥 Six parfait !");
  else if (n === 1) await ctx.send("😔 Un... dommage.");
}

async function playRoulette(ctx: GameContext): Promise<void> {
  const redSet = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]);
  await ctx.send("🎡 **Roulette**\nEnvoie `pair`, `impair`, `rouge`, `noir` ou un chiffre (0-36) pour parier.");
  const m = await waitText(ctx, 30);
  if (!m) return;
  const num = randomInt(0, 36);
  const color = redSet.has(num) ? "rouge" : num !== 0 ? "noir" : "vert";
  await ctx.send(`🎡 La roulette s'arrête sur **${num} ${color}** !`);
  const bet = m.content.trim().toLowerCase();
  const won =
    (bet === "pair" && num % 2 === 0 && num !== 0) ||
    (bet === "impair" && num % 2 === 1) ||
    (bet === "rouge" && color === "rouge") ||
    (bet === "noir" && color === "noir") ||
    (/^\d+$/.test(bet) && Number.parseInt(bet, 10) === num);
  if (won) await ctx.send("🏆 Tu gagnes ton pari !");
  else if (["pair", "impair", "rouge", "noir"].includes(bet) || /^\d+$/.test(bet)) {
    await ctx.send("😔 Perdu, la maison gagne.");
  } else {
    await ctx.send("❌ Mise invalide.");
  }
}

async function playMachineSous(ctx: GameContext): Promise<void> {
  const symbols = ["🍒", "🍋", "🍊", "🔔", "💎", "7️⃣"];
  const reels = Array.from({ length: 3 }, () => randomChoice(symbols));
  await ctx.send(`🎰 **Machine à sous**\n${reels.join(" | ")}`);
  const uniq = new Set(reels).size;
  if (uniq === 1) await ctx.send("💥 **JACKPOT !** Triple gagnant !");
  else if (uniq === 2) await ctx.send("🎉 Deux symboles identiques, petit gain !");
  else await ctx.send("😅 Rien cette fois. Retente ta chance !");
}

async function playBouleMagique(ctx: GameContext): Promise<void> {
  const answers = [
    "Oui, sans hésitation.", "Non, certainement pas.", "Peut-être bien...",
    "Demande-moi plus tard.", "Les signes disent oui.", "Ne compte pas là-dessus.",
    "Absolument !", "Je préfère ne pas répondre.", "C'est très probable.",
    "Mes sources disent non.", "Ça semble être une excellente idée.",
    "Réfléchis encore un peu.", "C'est écrit dans les étoiles.",
    "Fais confiance à ton instinct.", "C'est peu probable.",
  ];
  await ctx.send("🔮 **Boule magique**\nPose ta question, je te répondrai. Envoie ta question.");
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Pas de question.");
    return;
  }
  await ctx.send(`🔮 Réponse : *${randomChoice(answers)}*`);
}

async function playNombreAleatoire(ctx: GameContext): Promise<void> {
  const low = randomInt(1, 50);
  const high = low + randomInt(10, 200);
  await ctx.send(
    `🔢 **Nombre aléatoire**\nEnvoie une plage, ex : \`1 100\` (deux nombres).\nAstuce : par défaut, je choisis entre ${low} et ${high}.`
  );
  const m = await waitText(ctx, 30);
  let a = low;
  let b = high;
  if (m) {
    const parts = m.content.trim().split(/\s+/);
    const p0 = Number.parseInt(parts[0] ?? "", 10);
    const p1 = Number.parseInt(parts[1] ?? "", 10);
    if (!Number.isNaN(p0) && !Number.isNaN(p1)) {
      a = p0;
      b = p1;
    }
  }
  if (a > b) [a, b] = [b, a];
  await ctx.send(`🎲 Nombre tiré : **${randomInt(a, b)}** (entre ${a} et ${b}).`);
}

async function playHoroscope(ctx: GameContext): Promise<void> {
  const signs = [
    "Bélier", "Taureau", "Gémeaux", "Cancer", "Lion", "Vierge",
    "Balance", "Scorpion", "Sagittaire", "Capricorne", "Verseau", "Poissons",
  ];
  await ctx.send("⭐ **Horoscope**\nQuel est ton signe ? Envoie-le.");
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Pas de signe.");
    return;
  }
  const signInput = m.content.trim().toLowerCase();
  const sign = signs.find((s) => signInput.includes(s.toLowerCase())) ?? "un signe envoûtant";
  const fortunes = [
    "Les étoiles te réservent une belle surprise aujourd'hui.",
    "Sois audacieux, une opportunité frappe à ta porte.",
    "Une rencontre marquante approche.",
    "Prends du temps pour toi, l'énergie est en ta faveur.",
    "Un projet démarrera bien. Persévère.",
    "Une décision importante se profile. Fais confiance à ton instinct.",
    "La chance sourit aux audacieux aujourd'hui.",
    "Méfie-toi des voyages improvisés... ou pas !",
  ];
  await ctx.send(`♈ **${sign}** : ${randomChoice(fortunes)}`);
}

const utilityGames = [
  new Game({ name: "pierre_feuille_ciseaux", title: "Pierre-Feuille-Ciseaux", category: "Ambiance", description: "Joue au PFC contre le bot.", play: playPfc, aliases: ["pfc", "chifoumi", "pierrefeuilleciseaux"], duration: "30 s" }),
  new Game({ name: "pile_ou_face", title: "Pile ou Face", category: "Ambiance", description: "Parie pile ou face avec le bot.", play: playPileOuFace, aliases: ["pile_face", "coinflip"], duration: "30 s" }),
  new Game({ name: "lance_des", title: "Lancer de dé", category: "Ambiance", description: "Lance un dé à 6 faces.", play: playLanceDes, aliases: ["de", "roll_dice"], duration: "10 s" }),
  new Game({ name: "roulette", title: "Roulette", category: "Ambiance", description: "Parie sur la roulette de casino virtuelle.", play: playRoulette, aliases: ["roulette_casino"], duration: "1 min" }),
  new Game({ name: "machine_a_sous", title: "Machine à sous", category: "Ambiance", description: "Tente le jackpot à la machine à sous.", play: playMachineSous, aliases: ["slot", "bandit_manchot"], duration: "30 s" }),
  new Game({ name: "boule_magique", title: "Boule magique", category: "Ambiance", description: "Pose une question, reçois une réponse mystique.", play: playBouleMagique, aliases: ["magic8", "8ball"], duration: "30 s" }),
  new Game({ name: "nombre_aleatoire", title: "Nombre aléatoire", category: "Ambiance", description: "Tire un nombre aléatoire dans une plage.", play: playNombreAleatoire, aliases: ["random_number", "aleatoire"], duration: "30 s" }),
  new Game({ name: "horoscope", title: "Horoscope", category: "Ambiance", description: "Reçois ta prédiction du jour.", play: playHoroscope, aliases: ["astro"], duration: "30 s" }),
];

for (const g of utilityGames) gameRegistry.register(g);
