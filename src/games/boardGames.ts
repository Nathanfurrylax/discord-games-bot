import { Game, GameContext } from "./base.js";
import { gameRegistry } from "./registry.js";
import { randomChoice, randomInt, sleep, waitText } from "./utils.js";

// ---------------------------------------------------------------------------
// MORPION / TIC-TAC-TOE
// ---------------------------------------------------------------------------

function tictactoeBoard(cells: (string | null)[]): string {
  const rows: string[] = [];
  for (let i = 0; i < 9; i += 3) {
    const row = [0, 1, 2]
      .map((j) => (cells[i + j] ? cells[i + j]! : String(i + j + 1)))
      .join(" ║ ");
    rows.push("  " + row);
  }
  return rows.join("\n ═══╬═══╬═══ \n");
}

function tttWinner(cells: (string | null)[]): string | null {
  const lines = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6],
  ];
  for (const [a, b, c] of lines) {
    if (cells[a] && cells[a] === cells[b] && cells[a] === cells[c]) {
      return cells[a];
    }
  }
  return null;
}

function tttAi(cells: (string | null)[], botPiece: string): number {
  const opp = botPiece === "O" ? "X" : "O";
  for (let i = 0; i < 9; i++) {
    if (!cells[i]) {
      cells[i] = botPiece;
      const w = tttWinner(cells);
      cells[i] = null;
      if (w === botPiece) return i;
    }
  }
  for (let i = 0; i < 9; i++) {
    if (!cells[i]) {
      cells[i] = opp;
      const w = tttWinner(cells);
      cells[i] = null;
      if (w === opp) return i;
    }
  }
  for (const i of [4, 0, 2, 6, 8, 1, 3, 5, 7]) {
    if (!cells[i]) return i;
  }
  return -1;
}

async function playTictactoe(ctx: GameContext): Promise<void> {
  const cells: (string | null)[] = Array(9).fill(null);
  const humanPiece = randomChoice(["X", "O"]);
  const botPiece = humanPiece === "X" ? "O" : "X";
  let turn = "X";
  const starterNote =
    `Tu joues **${humanPiece}**, je joue **${botPiece}**.\n` +
    (turn === humanPiece ? "Tu commences !" : "Je commence !");

  await ctx.send(
    `🎮 **Morpion**\n${starterNote}\n\`\`\`\n${tictactoeBoard(cells)}\n\`\`\``
  );

  while (true) {
    if (turn === humanPiece) {
      const moveMsg = await waitText(ctx, 45);
      if (!moveMsg) {
        await ctx.send("⏱️ Temps écoulé, partie annulée.");
        return;
      }
      const pos = Number.parseInt(moveMsg.content.trim(), 10) - 1;
      if (Number.isNaN(pos) || pos < 0 || pos > 8 || cells[pos] !== null) {
        await ctx.send("❌ Coup invalide. Envoie un chiffre de 1 à 9 (case libre).");
        continue;
      }
      cells[pos] = humanPiece;
    } else {
      await sleep(700, ctx.signal);
      const pos = tttAi(cells, botPiece);
      if (pos < 0) break;
      cells[pos] = botPiece;
    }

    const win = tttWinner(cells);
    const full = cells.every((c) => c !== null);
    await ctx.send(`\n\`\`\`\n${tictactoeBoard(cells)}\n\`\`\``);

    if (win) {
      await ctx.send(
        win === humanPiece
          ? "🎉 **Tu as gagné !** Bien joué."
          : "🤖 J'ai gagné ! Une revanche ?"
      );
      return;
    }
    if (full) {
      await ctx.send("🤝 **Égalité !**");
      return;
    }
    turn = turn === "X" ? "O" : "X";
  }
}

// ---------------------------------------------------------------------------
// PUISSANCE 4
// ---------------------------------------------------------------------------

const ROWS = 6;
const COLS = 7;

function p4Board(grid: string[][]): string {
  const lines: string[] = [];
  for (let r = 0; r < ROWS; r++) {
    lines.push("| " + grid[r].map((c) => (c ? c : "·")).join(" | ") + " |");
  }
  lines.push("  " + Array.from({ length: COLS }, (_, c) => c + 1).join("   "));
  return lines.join("\n");
}

function p4Drop(grid: string[][], col: number, piece: string): boolean {
  for (let r = ROWS - 1; r >= 0; r--) {
    if (!grid[r][col]) {
      grid[r][col] = piece;
      return true;
    }
  }
  return false;
}

function p4Winner(grid: string[][]): string | null {
  const dirs = [
    [0, 1],
    [1, 0],
    [1, 1],
    [1, -1],
  ];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const piece = grid[r][c];
      if (!piece) continue;
      for (const [dr, dc] of dirs) {
        let count = 0;
        for (let i = 0; i < 4; i++) {
          const rr = r + i * dr;
          const cc = c + i * dc;
          if (rr >= 0 && rr < ROWS && cc >= 0 && cc < COLS && grid[rr][cc] === piece) {
            count++;
          }
        }
        if (count === 4) return piece;
      }
    }
  }
  return null;
}

function p4BestCol(grid: string[][], piece: string): number {
  const opp = piece === "🟡" ? "🔴" : "🟡";
  for (let col = 0; col < COLS; col++) {
    const test = grid.map((row) => [...row]);
    if (p4Drop(test, col, piece) && p4Winner(test) === piece) return col;
  }
  for (let col = 0; col < COLS; col++) {
    const test = grid.map((row) => [...row]);
    if (p4Drop(test, col, opp) && p4Winner(test) === opp) return col;
  }
  for (const col of [3, 2, 4, 1, 5, 0, 6]) {
    if (!grid[0][col]) return col;
  }
  return 0;
}

async function playPuissance4(ctx: GameContext): Promise<void> {
  const grid: string[][] = Array.from({ length: ROWS }, () => Array(COLS).fill(""));
  const human = randomChoice(["🔴", "🟡"]);
  const bot = human === "🔴" ? "🟡" : "🔴";
  await ctx.send(
    `🧩 **Puissance 4**\nTu joues ${human}, je joue ${bot}.\n` +
      `Envoie un numéro de colonne (1-7) pour jouer.\n\`\`\`\n${p4Board(grid)}\n\`\`\``
  );
  let move = 0;
  while (move < 42) {
    if (move % 2 === 0) {
      const moveMsg = await waitText(ctx, 45);
      if (!moveMsg) {
        await ctx.send("⏱️ Temps écoulé.");
        return;
      }
      const col = Number.parseInt(moveMsg.content.trim(), 10) - 1;
      if (Number.isNaN(col) || col < 0 || col >= COLS) {
        await ctx.send("❌ Envoie un numéro de colonne entre 1 et 7.");
        continue;
      }
      if (!p4Drop(grid, col, human)) {
        await ctx.send("❌ Colonne pleine !");
        continue;
      }
    } else {
      await sleep(750, ctx.signal);
      const col = p4BestCol(grid, bot);
      p4Drop(grid, col, bot);
    }

    await ctx.send(`\`\`\`\n${p4Board(grid)}\n\`\`\``);
    const win = p4Winner(grid);
    if (win) {
      await ctx.send(win === human ? "🎉 Tu gagnes ! Chapeau." : "🤖 J'ai gagné !");
      return;
    }
    if (grid.every((row) => row.every(Boolean))) {
      await ctx.send("🤝 Match nul !");
      return;
    }
    move++;
  }
}

// ---------------------------------------------------------------------------
// GOMOKU (9x9)
// ---------------------------------------------------------------------------

const GM_N = 9;

function gomokuBoard(grid: string[][]): string {
  const hdr = "   " + Array.from({ length: GM_N }, (_, c) => c % 10).join(" ");
  const lines = [hdr];
  for (let r = 0; r < GM_N; r++) {
    lines.push(`${String(r).padStart(2, " ")} ` + grid[r].map((c) => c || "·").join(" "));
  }
  return lines.join("\n");
}

function gomokuWinner(grid: string[][], r: number, c: number): boolean {
  const piece = grid[r][c];
  if (!piece) return false;
  for (const [dr, dc] of [[0, 1], [1, 0], [1, 1], [1, -1]]) {
    let count = 1;
    for (const s of [1, -1]) {
      let rr = r + dr * s;
      let cc = c + dc * s;
      while (rr >= 0 && rr < GM_N && cc >= 0 && cc < GM_N && grid[rr][cc] === piece) {
        count++;
        rr += dr * s;
        cc += dc * s;
      }
    }
    if (count >= 5) return true;
  }
  return false;
}

function gomokuAi(grid: string[][], botPiece: string): [number, number] {
  const opp = botPiece === "X" ? "O" : "X";
  let best: [number, number] | null = null;
  let bestScore = -1;
  for (let r = 0; r < GM_N; r++) {
    for (let c = 0; c < GM_N; c++) {
      if (grid[r][c]) continue;
      let score = Math.random() * 0.5;
      for (const piece of [botPiece, opp]) {
        grid[r][c] = piece;
        if (gomokuWinner(grid, r, c)) {
          score += piece === botPiece ? 100 : 80;
        }
        for (let dr = -1; dr <= 1; dr++) {
          for (let dc = -1; dc <= 1; dc++) {
            const rr = r + dr;
            const cc = c + dc;
            if (rr >= 0 && rr < GM_N && cc >= 0 && cc < GM_N && grid[rr][cc] === piece) {
              score += 3;
            }
          }
        }
        grid[r][c] = "";
      }
      if (score > bestScore) {
        bestScore = score;
        best = [r, c];
      }
    }
  }
  return best ?? [Math.floor(GM_N / 2), Math.floor(GM_N / 2)];
}

async function playGomoku(ctx: GameContext): Promise<void> {
  const grid: string[][] = Array.from({ length: GM_N }, () => Array(GM_N).fill(""));
  const human = randomChoice(["X", "O"]);
  const bot = human === "X" ? "O" : "X";
  await ctx.send(
    `⚫ **Gomoku** (5 alignés)\nTu joues ${human}, je joue ${bot}.\n` +
      `Envoie \`ligne,colonne\` (ex : \`4,4\`, indices 0-8).\n\`\`\`\n${gomokuBoard(grid)}\n\`\`\``
  );
  let move = 0;
  while (move < 81) {
    let r = 0;
    let c = 0;
    if (move % 2 === 0) {
      const m = await waitText(ctx, 45);
      if (!m) {
        await ctx.send("⏱️ Temps écoulé.");
        return;
      }
      const parts = m.content.replace(/\s+/g, "").split(",");
      r = Number.parseInt(parts[0] ?? "", 10);
      c = Number.parseInt(parts[1] ?? "", 10);
      if (Number.isNaN(r) || Number.isNaN(c) || r < 0 || r >= GM_N || c < 0 || c >= GM_N) {
        await ctx.send("❌ Format : `ligne,colonne` (ex : `4,4`).");
        continue;
      }
      if (grid[r][c]) {
        await ctx.send("❌ Case occupée !");
        continue;
      }
      grid[r][c] = human;
    } else {
      await sleep(700, ctx.signal);
      [r, c] = gomokuAi(grid, bot);
      grid[r][c] = bot;
    }
    await ctx.send(`\`\`\`\n${gomokuBoard(grid)}\n\`\`\``);
    if (gomokuWinner(grid, r, c)) {
      await ctx.send(
        move % 2 === 0 ? "🎉 Tu gagnes, 5 alignés !" : "🤖 J'ai aligné 5 jetons !"
      );
      return;
    }
    move++;
  }
  await ctx.send("🤝 Égalité, grille pleine !");
}

// ---------------------------------------------------------------------------
// ALLUMETTES
// ---------------------------------------------------------------------------

async function playAllumettes(ctx: GameContext): Promise<void> {
  let n = randomInt(15, 25);
  await ctx.send(
    `🔥 **Allumettes**\nIl y a **${n}** allumettes. Chacun retire 1 à 3.\n` +
      `Celui qui prend la dernière perd. Envoie un nombre (1-3).\n` +
      `\`${"|".repeat(Math.min(n, 40))}\``
  );
  while (n > 0) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const take = Number.parseInt(m.content.trim(), 10);
    if (Number.isNaN(take) || take < 1 || take > 3 || take > n) {
      await ctx.send("❌ Choisis un nombre entre 1 et 3 (et ≤ restant).");
      continue;
    }
    n -= take;
    if (n <= 0) {
      await ctx.send("💀 Tu as pris la dernière allumette : **tu perds !**");
      return;
    }
    let botTake = (n - 1) % 4;
    if (botTake === 0) botTake = 1;
    botTake = Math.min(botTake, n);
    n -= botTake;
    await ctx.send(
      `🤖 Je retire **${botTake}** allumette(s). Il en reste **${n}**.\n\`${"|".repeat(Math.min(n, 40))}\``
    );
    if (n <= 0) {
      await ctx.send("🏆 J'ai pris la dernière, **tu gagnes !**");
      return;
    }
  }
}

// ---------------------------------------------------------------------------
// BATAILLE NAVALE (mini 5x5)
// ---------------------------------------------------------------------------

const BN_N = 5;

function bnBoardGrid(grid: string[][], reveal = false): string {
  const rows = ["   " + Array.from({ length: BN_N }, (_, c) => c).join(" ")];
  for (let r = 0; r < BN_N; r++) {
    let line = `${r}  `;
    for (let c = 0; c < BN_N; c++) {
      const cell = grid[r][c];
      if (cell === "B") line += reveal ? "B " : "· ";
      else if (cell === "X") line += "💥 ";
      else line += "· ";
    }
    rows.push(line);
  }
  return rows.join("\n");
}

async function playBatailleNavale(ctx: GameContext): Promise<void> {
  const botGrid: string[][] = Array.from({ length: BN_N }, () => Array(BN_N).fill(""));
  const myGrid: string[][] = Array.from({ length: BN_N }, () => Array(BN_N).fill(""));
  const ships = 3;
  let placed = 0;
  while (placed < ships) {
    const r = randomInt(0, BN_N - 1);
    const c = randomInt(0, BN_N - 1);
    if (!botGrid[r][c]) {
      botGrid[r][c] = "B";
      placed++;
    }
  }
  let myPlaced = 0;
  while (myPlaced < ships) {
    const r = randomInt(0, BN_N - 1);
    const c = randomInt(0, BN_N - 1);
    if (!myGrid[r][c]) {
      myGrid[r][c] = "B";
      myPlaced++;
    }
  }

  await ctx.send(
    `⚓ **Bataille navale** (mini)\nLe bot cache ${ships} navires. ` +
      `Coule ses ${ships} navires avant qu'il ne coule les tiens.\n` +
      `Envoie \`ligne,colonne\` (0-4). Ta grille :\n\`\`\`\n${bnBoardGrid(myGrid, true)}\n\`\`\``
  );

  let playerHits = 0;
  let botHits = 0;
  const botTried = new Set<string>();

  while (playerHits < ships && botHits < ships) {
    const m = await waitText(ctx, 45);
    if (!m) {
      await ctx.send("⏱️ Temps écoulé.");
      return;
    }
    const parts = m.content.replace(/\s+/g, "").split(",");
    const r = Number.parseInt(parts[0] ?? "", 10);
    const c = Number.parseInt(parts[1] ?? "", 10);
    if (Number.isNaN(r) || Number.isNaN(c) || r < 0 || r >= BN_N || c < 0 || c >= BN_N) {
      await ctx.send("❌ Coordonnées hors grille (0-4). Format : `ligne,colonne`.");
      continue;
    }
    if (botGrid[r][c] === "B") {
      botGrid[r][c] = "X";
      playerHits++;
      await ctx.send("🎯 **Touché !**");
    } else {
      await ctx.send("💨 Raté.");
    }
    if (playerHits >= ships) break;

    let br = 0;
    let bc = 0;
    do {
      br = randomInt(0, BN_N - 1);
      bc = randomInt(0, BN_N - 1);
    } while (botTried.has(`${br},${bc}`));
    botTried.add(`${br},${bc}`);

    if (myGrid[br][bc] === "B") {
      myGrid[br][bc] = "X";
      botHits++;
      await ctx.send(`💥 Le bot t'a **touché** en (${br},${bc}) !`);
    } else {
      myGrid[br][bc] = "M";
      await ctx.send(`🤖 Le bot tire en (${br},${bc}) et rate.`);
    }
    await ctx.send(`Ta grille :\n\`\`\`\n${bnBoardGrid(myGrid, true)}\n\`\`\``);
  }

  if (playerHits >= ships) {
    await ctx.send("🏆 Tu as coulé tous les navires ennemis ! Tu gagnes.");
  } else {
    await ctx.send(`⚓ Mes navires ont coulé les tiens. Je gagne !\n\`\`\`\n${bnBoardGrid(botGrid, true)}\n\`\`\``);
  }
}

const boardGames = [
  new Game({
    name: "tictactoe",
    title: "Morpion",
    category: "Plateau",
    description: "Morpion contre le bot (X/O, cases 1-9).",
    play: playTictactoe,
    aliases: ["tictac", "morpion", "tic_tac_toe"],
    duration: "1-2 min",
  }),
  new Game({
    name: "puissance4",
    title: "Puissance 4",
    category: "Plateau",
    description: "Alignez 4 jetons contre le bot (colonnes 1-7).",
    play: playPuissance4,
    aliases: ["p4", "puissance_4", "connect4"],
    duration: "2-3 min",
  }),
  new Game({
    name: "gomoku",
    title: "Gomoku",
    category: "Plateau",
    description: "Alignez 5 jetons sur une grille 9x9 contre le bot.",
    play: playGomoku,
    aliases: ["5_alignes", "gomuko"],
    duration: "3-5 min",
  }),
  new Game({
    name: "allumettes",
    title: "Allumettes",
    category: "Plateau",
    description: "Retirez 1 à 3 allumettes ; celui qui prend la dernière perd.",
    play: playAllumettes,
    aliases: ["nim", "alumettes"],
    duration: "1 min",
  }),
  new Game({
    name: "bataille_navale",
    title: "Bataille navale",
    category: "Plateau",
    description: "Mini-bataille navale 5x5 contre le bot (3 navires).",
    play: playBatailleNavale,
    aliases: ["navale", "bataille"],
    duration: "3-4 min",
  }),
];

for (const g of boardGames) gameRegistry.register(g);
