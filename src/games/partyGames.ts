import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, waitText } from "./utils.js";

const WOULD_YOU_RATHER: [string, string][] = [
  ["Perdre l'ouïe", "Perdre la vue"],
  ["Ne plus jamais manger de chocolat", "Ne plus jamais regarder de films"],
  ["Être célèbre pour toujours", "Être riche pour toujours"],
  ["Vivre dans l'espace", "Vivre sous l'océan"],
  ["Pouvoir voler", "Pouvoir être invisible"],
  ["Avoir un chat géant", "Avoir un chien géant"],
  ["Ne manger que des pizzas", "Ne manger que des sushis"],
  ["Revivre une journée de ton enfance", "Voir l'avenir"],
  ["Être toujours en retard", "Toujours arriver trop tôt"],
  ["Avoir le super pouvoir de lire dans les pensées", "Parler toutes les langues"],
  ["Vivre dans un monde sans internet", "Vivre dans un monde sans électricité"],
  ["Perdre tous tes cheveux", "Perdre toutes tes dents"],
  ["Pouvoir remonter le temps", "Pouvoir arrêter le temps"],
  ["Être un héros de dessin animé", "Être un super-héros de film"],
  ["Manger des aliments sans goût", "Entendre sans arrêt une chanson"],
];

const TRUE_OR_FALSE: [string, boolean][] = [
  ["Un animal peut être gaucher.", true],
  ["L'eau bout plus vite en altitude.", true],
  ["Le miel ne se périme jamais.", true],
  ["La Terre est le plus grand objet du système solaire.", false],
  ["Les flamants roses naissent roses.", false],
  ["Une journée sur Vénus dure plus longtemps qu'une année sur Vénus.", true],
  ["Les oignons font pleurer à cause d'un gaz.", true],
  ["Les chauves-souris sont aveugles.", false],
  ["Les pingouins peuvent voler.", false],
  ["Eiffel a construit la Tour Eiffel pour l'expo universelle de 1889.", true],
  ["Les poissons rouges n'ont que 3 secondes de mémoire.", false],
  ["Le verre est un liquide à très haute viscosité.", false],
  ["Un groupe de flamants roses s'appelle un 'flamboiement'.", true],
  ["Les araignées ont 6 pattes.", false],
  ["Le lait contient du calcium.", true],
];

const TWENTY_QUESTIONS_SUBJECTS = [
  "un éléphant", "un vélo", "un ordinateur", "une pizza", "la Tour Eiffel",
  "un livre", "une guitare", "un avion", "un pingouin", "un smartphone",
  "une montagne", "une horloge", "un ballon de foot", "une lampe",
  "un bateau", "un arbre", "une voiture", "un chien", "un ballon",
  "une piscine", "un train", "un parapluie", "une guitare électrique",
];

async function playWouldYouRather(ctx: GameContext): Promise<void> {
  const [a, b] = randomChoice(WOULD_YOU_RATHER);
  await ctx.send(
    `🤔 **Would You Rather**\n1️⃣ ${a}\n2️⃣ ${b}\nEnvoie \`1\` ou \`2\`.`
  );
  const m = await waitText(ctx, 45);
  if (!m) await ctx.send("⏱️ Pas de réponse. Chacun ses goûts !");
  else await ctx.send("D'accord, choix noté ! Bon courage pour le dire aux autres 😄");
}

async function playVraiFaux(ctx: GameContext): Promise<void> {
  const [statement, truth] = randomChoice(TRUE_OR_FALSE);
  await ctx.send(`❓ **Vrai ou Faux**\n« ${statement} »\nEnvoie \`vrai\` ou \`faux\`.`);
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const ans = m.content.trim().toLowerCase();
  let user: boolean;
  if (["vrai", "true", "v", "1"].includes(ans)) user = true;
  else if (["faux", "false", "f", "0"].includes(ans)) user = false;
  else {
    await ctx.send("❌ Envoie `vrai` ou `faux`.");
    return;
  }
  if (user === truth) await ctx.send("✅ Bonne réponse !");
  else await ctx.send(`❌ Raté ! C'était ${truth ? "vrai" : "faux"}.`);
}

async function play20Questions(ctx: GameContext): Promise<void> {
  const subject = randomChoice(TWENTY_QUESTIONS_SUBJECTS);
  await ctx.send(
    `❓ **20 Questions**\nJ'ai choisi un objet/sujet en secret.\n` +
      "Pose des questions oui/non pour le deviner. Envoie `devinette <mot>` pour essayer de deviner, sinon pose ta question."
  );
  let questions = 0;
  while (questions < 20) {
    const m = await waitText(ctx, 60);
    if (!m) {
      await ctx.send(`⏱️ Temps écoulé. C'était **${subject}**.`);
      return;
    }
    const text = m.content.trim();
    if (text.toLowerCase().startsWith("devinette")) {
      const guess = text.slice("devinette".length).trim().toLowerCase();
      if (guess && subject.toLowerCase().includes(guess)) {
        await ctx.send(`🎉 **Bien joué, c'était bien ${subject} !**`);
        return;
      }
      await ctx.send(`❌ Non, ce n'est pas ça. C'était **${subject}**. Fin de partie.`);
      return;
    }
    const answer = randomChoice(["Oui", "Non"]);
    questions++;
    await ctx.send(`🤖 ${answer}. (Question ${questions}/20)`);
  }
  await ctx.send(`🛑 20 questions écoulées ! C'était **${subject}**.`);
}

async function playVeriteOuAction(ctx: GameContext): Promise<void> {
  const truths = [
    "Quelle est ta plus grande peur ?",
    "Quelle est ta plus grande fierté ?",
    "As-tu déjà menti à un proche ?",
    "Quel est ton pire souvenir de vacances ?",
    "Quel est ton rêve le plus fou ?",
    "Qui est la personne que tu admires le plus ?",
    "Quelle est la chose la plus embarrassante que tu aies faite ?",
    "As-tu déjà eu un coup de foudre ?",
    "Quel est ton plat préféré ?",
  ];
  const actions = [
    "Fais 10 pompes maintenant !",
    "Chante une chanson en voix de fausset.",
    "Imite un animal pendant 10 secondes.",
    "Parle en accent anglais pendant une minute.",
    "Envoie un emoji à la première personne de tes contacts.",
    "Danse pendant 15 secondes.",
    "Raconte une blague ratée.",
    "Fais le tour de la pièce comme un robot.",
  ];
  await ctx.send("🎭 **Vérité ou Action** ? Réponds `verite` ou `action`.");
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send("⏱️ Temps écoulé.");
    return;
  }
  const ans = m.content.trim().toLowerCase();
  if (["verite", "vérité", "vrai"].includes(ans)) {
    await ctx.send(`🤫 **Vérité** : ${randomChoice(truths)}`);
  } else if (["action", "act"].includes(ans)) {
    await ctx.send(`💃 **Action** : ${randomChoice(actions)}`);
  } else {
    await ctx.send("❌ Envoie `verite` ou `action`.");
  }
}

async function playEmojiDevine(ctx: GameContext): Promise<void> {
  const riddles: [string, string][] = [
    ["🦁👑", "Le roi des animaux (lion)"],
    ["🌊🦈", "Le prédateur des océans (requin)"],
    ["🍕🧀", "La spécialité italienne (pizza)"],
    ["🎸🎤", "Le groupe de rock en concert"],
    ["🥶❄️", "L'hiver"],
    ["☀️🌵", "Le désert chaud"],
    ["⚽🥅", "Le football"],
    ["🚗🏁", "La course automobile"],
    ["📚🏫", "L'école"],
    ["💻⌨️", "L'ordinateur"],
    ["🏰🛡️", "L'ère médiévale"],
    ["🍎🥧", "La tarte aux pommes"],
    ["🌙🌃", "La nuit"],
    ["🐝🍯", "Le miel"],
    ["🚀🌌", "L'univers / l'espace"],
  ];
  const [emoji, answer] = randomChoice(riddles);
  await ctx.send(`🧩 **Émoji devine**\nQu'est-ce que ces émojis représentent ? ${emoji}\nEnvoie ta réponse.`);
  const m = await waitText(ctx, 45);
  if (!m) {
    await ctx.send(`⏱️ Temps écoulé. La réponse était : ${answer}.`);
    return;
  }
  const guess = m.content.trim().toLowerCase();
  if (answer.toLowerCase().includes(guess) || guess.includes(answer.split(" (")[0].toLowerCase())) {
    await ctx.send(`✅ Bonne réponse : ${answer} !`);
  } else {
    await ctx.send(`❌ La réponse était : ${answer}.`);
  }
}

const partyGames = [
  new Game({ name: "would_you_rather", title: "Would You Rather", category: "Fête", description: "Choisis entre deux dilemmes impossibles.", play: playWouldYouRather, aliases: ["wyr", "tu_prefererais"], duration: "1 min" }),
  new Game({ name: "vrai_faux", title: "Vrai ou Faux", category: "Fête", description: "Trouve si une affirmation est vraie ou fausse.", play: playVraiFaux, aliases: ["vraifaux", "truefalse"], duration: "1 min" }),
  new Game({ name: "20_questions", title: "20 Questions", category: "Fête", description: "Devine ce que le bot a choisi en posant jusqu'à 20 questions.", play: play20Questions, aliases: ["20questions", "20q"], duration: "3-4 min" }),
  new Game({ name: "verite_ou_action", title: "Vérité ou Action", category: "Fête", description: "Joue à vérité ou action avec le bot.", play: playVeriteOuAction, aliases: ["verite", "action", "v_action"], duration: "1 min" }),
  new Game({ name: "emoji_devine", title: "Émoji devine", category: "Fête", description: "Devine ce que représentent des émojis.", play: playEmojiDevine, aliases: ["emoji", "emojidevine"], duration: "1 min" }),
];

for (const g of partyGames) gameRegistry.register(g);
