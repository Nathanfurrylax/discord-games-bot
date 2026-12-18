import dotenv from "dotenv";
import express from "express";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { BotSessionManager } from "./src/bot/sessionManager.js";
import { gameRegistry } from "./src/games/loader.js";

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = 3000;
const HOST = "0.0.0.0";
const PREFIX = process.env.PREFIX || "!";
const DISCORD_TOKEN = process.env.DISCORD_TOKEN || "";

if (!DISCORD_TOKEN) {
  console.warn(
    "[Discord Games Bot] DISCORD_TOKEN not configured — running in interactive web channel simulator mode."
  );
}

const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

const sessionManager = new BotSessionManager(PREFIX);

app.get("/api/health", (_req, res) => {
  res.json({
    status: "ok",
    gamesCount: gameRegistry.size,
    categories: gameRegistry.categories,
    prefix: PREFIX,
    discordTokenConfigured: Boolean(DISCORD_TOKEN),
  });
});

app.get("/api/games", (req, res) => {
  const category = typeof req.query.category === "string" ? req.query.category : "";
  const query = typeof req.query.q === "string" ? req.query.q.toLowerCase().trim() : "";

  let games = category ? gameRegistry.byCategory(category) : gameRegistry.all;
  if (query) {
    games = games.filter(
      (g) =>
        g.name.toLowerCase().includes(query) ||
        g.title.toLowerCase().includes(query) ||
        g.description.toLowerCase().includes(query) ||
        g.aliases.some((a) => a.toLowerCase().includes(query))
    );
  }

  res.json({
    total: games.length,
    categories: gameRegistry.categories,
    games: games.map((g) => ({
      name: g.name,
      title: g.title,
      category: g.category,
      description: g.description,
      aliases: g.aliases,
      duration: g.duration,
    })),
  });
});

app.get("/api/stream/:sessionId", (req, res) => {
  const { sessionId } = req.params;
  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.flushHeaders?.();

  const unsubscribe = sessionManager.subscribe(sessionId, (event, data) => {
    res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  });

  const keepAlive = setInterval(() => {
    res.write(": ping\n\n");
  }, 20000);

  req.on("close", () => {
    clearInterval(keepAlive);
    unsubscribe();
  });
});

app.post("/api/command", async (req, res) => {
  const sessionId = typeof req.body?.sessionId === "string" ? req.body.sessionId : "default";
  const text = typeof req.body?.text === "string" ? req.body.text : "";
  if (!text.trim()) {
    res.status(400).json({ error: "Empty command or message" });
    return;
  }
  await sessionManager.handleUserInput(sessionId, text);
  res.json({ ok: true });
});

app.post("/api/react", async (req, res) => {
  const sessionId = typeof req.body?.sessionId === "string" ? req.body.sessionId : "default";
  const messageId = typeof req.body?.messageId === "string" ? req.body.messageId : "";
  const emoji = typeof req.body?.emoji === "string" ? req.body.emoji : "";
  if (!messageId || !emoji) {
    res.status(400).json({ error: "Missing messageId or emoji" });
    return;
  }
  await sessionManager.handleReaction(sessionId, messageId, emoji);
  res.json({ ok: true });
});

app.post("/api/stop", (req, res) => {
  const sessionId = typeof req.body?.sessionId === "string" ? req.body.sessionId : "default";
  sessionManager.stopActiveGame(sessionId);
  res.json({ ok: true });
});

app.get("*", (_req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

app.listen(PORT, HOST, () => {
  console.log(
    `Discord Games Bot running on http://${HOST}:${PORT} (${gameRegistry.size} games loaded)`
  );
});
