import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, randomSample, shuffle, waitText } from "./utils.js";

async function playMemoirePair(ctx: GameContext): Promise<void> {
  const emojis = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍐", "🍒", "🍉"];
  const picked = randomSample(emojis, 4);
  const chosen = shuffle([...picked, ...picked]);
  await ctx.send(
    "🧩 **Mémoire**\n8 cartes (4 paires) sont mélangées. " +
      "Envoie `retourner 1 5` pour révéler deux positions (1-8)."
  );
  const found = new Set<number>();
  let attempts = 0;
  while (found.size < 8) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const parts = m.content.replace(/retourner/gi, "").trim().split(/\s+/);
    const a = Number.parseInt(parts[0] ?? "", 10) - 1;
    const b = Number.parseInt(parts[1] ?? "", 10) - 1;
    if (Number.isNaN(a) || Number.isNaN(b) || a < 0 || a >= 8 || b < 0 || b >= 8 || a === b) {
      await ctx.send("❌ Format : `retourner 1 5` (indices 1-8, différents).");
      continue;
    }
    attempts++;
    if (chosen[a] === chosen[b] && !found.has(a) && !found.has(b)) {
      found.add(a);
      found.add(b);
      await ctx.send(`✅ Paire trouvée : ${chosen[a]} en ${a + 1} et ${b + 1} ! (${found.size / 2}/4 paires)`);
    } else {
      await ctx.send(`❌ ${chosen[a]} (pos ${a + 1}) et ${chosen[b]} (pos ${b + 1}) — pas une paire.`);
    }
  }
  await ctx.send(`🏆 **Jeu terminé en ${attempts} essais !** Belle mémoire.`);
}

async function playEstPremier(ctx: GameContext): Promise<void> {
  const num = randomChoice([7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 49, 51, 57, 63, 77, 91]);
  await ctx.send(`🔢 **Nombre premier ?**\n${num} est-il un nombre premier ? (oui/non)`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  let isPrime = num > 1;
  for (let i = 2; i * i <= num; i++) {
    if (num % i === 0) {
      isPrime = false;
      break;
    }
  }
  const val = ["oui", "o", "yes", "1", "true", "vrai"].includes(m.content.trim().toLowerCase());
  if (val === isPrime) await ctx.send(`✅ Bonne réponse ! ${num} est ${isPrime ? "premier" : "composé"}.`);
  else await ctx.send(`❌ ${num} est ${isPrime ? "premier" : "composé"}.`);
}

async function playTriangleArithmetique(ctx: GameContext): Promise<void> {
  const seqType = randomChoice(["add", "mul", "sqrt"]);
  let seq: number[] = [];
  let nxt: number | null = null;
  if (seqType === "add") {
    const a = randomInt(1, 5);
    const r = randomInt(2, 6);
    seq = Array.from({ length: 4 }, (_, i) => a + i * r);
    nxt = a + 4 * r;
  } else if (seqType === "mul") {
    const a = randomInt(1, 3);
    const r = randomInt(2, 4);
    seq = Array.from({ length: 4 }, (_, i) => a * r ** i);
    nxt = a * r ** 4;
  } else {
    const base = randomInt(2, 9);
    seq = [base ** 2, base, 1, 0];
    await ctx.send(`🎲 Suite : ${seq.join(", ")} — que vient-il ensuite ?`);
    await ctx.send("Réponse : 0 puis 1, 4, 9... (les carrés descendent puis remontent).");
    return;
  }
  await ctx.send(`🔢 **Suite de nombres**\nTrouve le nombre suivant : ${seq.join(", ")}, ?`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. La réponse était ${nxt}.`);
    return;
  }
  const user = Number.parseInt(m.content.trim(), 10);
  if (Number.isNaN(user)) await ctx.send("❌ Envoie un nombre.");
  else if (user === nxt) await ctx.send("🎉 Parfait !");
  else await ctx.send(`😅 La réponse était ${nxt}.`);
}

async function playChifoumiV2(ctx: GameContext): Promise<void> {
  await ctx.send("🪨📄✂️ **Chifoumi best of 3**\nEnvoie `pierre`, `feuille` ou `ciseaux`.");
  const beats: Record<string, string> = { pierre: "ciseaux", feuille: "pierre", ciseaux: "feuille" };
  let wins = 0;
  let round = 0;
  while (round < 3) {
    const m = await waitText(ctx, 30);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const choice = m.content.trim().toLowerCase();
    if (!(choice in beats)) {
      await ctx.send("❌ Choisis `pierre`, `feuille` ou `ciseaux`.");
      continue;
    }
    const bot = randomChoice(Object.keys(beats));
    await ctx.send(`Toi : ${choice} | Moi : ${bot}`);
    if (choice === bot) await ctx.send("Égalité");
    else if (beats[choice] === bot) {
      wins++;
      await ctx.send("Point pour toi !");
    } else {
      await ctx.send("Point pour moi !");
    }
    round++;
    if (round < 3) await ctx.send(`Score : toi ${wins}/3`);
  }
  await ctx.send(`🏁 Résultat : toi ${wins}/3${wins >= 2 ? " — tu gagnes !" : " — je gagne."}`);
}

async function playChoisirSonAventure(ctx: GameContext): Promise<void> {
  await ctx.send(
    "📖 **Choisis ton aventure**\nTu marches dans une forêt sombre. Deux chemins s'offrent :\n" +
      "1️⃣ Prendre le sentier à gauche\n2️⃣ Prendre le sentier à droite\nEnvoie `1` ou `2`."
  );
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  if (m.content.trim() === "1") {
    await ctx.send("🌲 Tu découvres une clairière avec une fontaine magique. Tu bois et gagnes +10 points d'énergie !");
  } else {
    await ctx.send("🕳️ Tu tombes dans un trou... mais tu atterris sur un lit de feuilles. Peur, mais pas de blessure !");
  }
}

async function playLettreChinoise(ctx: GameContext): Promise<void> {
  const letter = randomChoice("ABCDEFGHIJKLMNOPRSTUV".split(""));
  await ctx.send(`🔤 **Le mot à ${letter}**\nEnvoie un mot commençant par ${letter}.`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const text = m.content.trim();
  if (text.toLowerCase().startsWith(letter.toLowerCase())) {
    await ctx.send(`✅ \`${text}\` commence bien par ${letter} — point gagné !`);
  } else {
    await ctx.send(`❌ \`${text}\` ne commence pas par ${letter}.`);
  }
}

async function playQuizLive(ctx: GameContext): Promise<void> {
  const questions: [string, string][] = [
    ["Combien font 7 x 8 ?", "56"],
    ["Quelle est la capitale du Japon ?", "tokyo"],
    ["Quel est le plus grand océan ?", "pacifique"],
    ["Combien de mois y a-t-il dans une année ?", "12"],
    ["Quel est le contraire de chaud ?", "froid"],
    ["Combien de jours dans une semaine ?", "7"],
  ];
  const [q, a] = randomChoice(questions);
  await ctx.send(`⚡ **Question éclair**\n${q}\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 30);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. Réponse : ${a}.`);
    return;
  }
  if (m.content.trim().toLowerCase() === a) await ctx.send("✅ Bonne réponse !");
  else await ctx.send(`❌ La réponse était : ${a}.`);
}

const moreGames = [
  new Game({ name: "memoire_pair", title: "Mémoire (paires)", category: "Réflexe", description: "Retrouve les paires d'émojis cachées.", play: playMemoirePair, aliases: ["memoire_paires"], duration: "2-3 min" }),
  new Game({ name: "est_premier", title: "Est-ce premier ?", category: "Maths", description: "Dis si un nombre est premier.", play: playEstPremier, aliases: ["premier"], duration: "30 s" }),
  new Game({ name: "suite_nombres", title: "Suite de nombres", category: "Maths", description: "Trouve le nombre suivant dans une suite.", play: playTriangleArithmetique, aliases: ["suite_nb", "triangulaire"], duration: "1 min" }),
  new Game({ name: "chifoumi_v2", title: "Chifoumi (best of 3)", category: "Ambiance", description: "Pierre-feuille-ciseaux en 3 manches.", play: playChifoumiV2, aliases: ["pfc_v2", "chifoumi2"], duration: "1 min" }),
  new Game({ name: "aventure", title: "Choisis ton aventure", category: "Fête", description: "Une mini-aventure à choix multiples.", play: playChoisirSonAventure, aliases: ["histoire_interactive"], duration: "1 min" }),
  new Game({ name: "lettre_chinoise", title: "Le mot à XX", category: "Mots", description: "Envoie un mot commençant par une lettre imposée.", play: playLettreChinoise, aliases: ["lettre_precise"], duration: "30 s" }),
  new Game({ name: "question_eclair", title: "Question éclair", category: "Quiz", description: "Une question de culture générale rapide.", play: playQuizLive, aliases: ["eclair", "flash"], duration: "30 s" }),
];

for (const g of moreGames) gameRegistry.register(g);
