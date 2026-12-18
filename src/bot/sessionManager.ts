import crypto from "node:crypto";
import {
  EmbedData,
  Game,
  GameCancelledError,
  GameContext,
  IncomingMessage,
  SendPayload,
  SentMessage,
} from "../games/base.js";
import { gameRegistry } from "../games/loader.js";

export interface ChannelMessage {
  id: string;
  author: "user" | "bot";
  authorName: string;
  content?: string;
  embed?: EmbedData;
  reactions: string[];
  timestamp: string;
  waitingForReaction?: boolean;
}

type SseListener = (event: string, data: unknown) => void;

interface PendingTextWaiter {
  resolve: (msg: IncomingMessage | null) => void;
  timer: ReturnType<typeof setTimeout>;
}

interface PendingReactionWaiter {
  messageId: string;
  allowedEmojis: string[];
  resolve: (emoji: string | null) => void;
  timer: ReturnType<typeof setTimeout>;
}

interface ChannelSession {
  id: string;
  messages: ChannelMessage[];
  listeners: Set<SseListener>;
  activeAbort: AbortController | null;
  activeGameName: string | null;
  textWaiter: PendingTextWaiter | null;
  reactionWaiter: PendingReactionWaiter | null;
}

const SLASH_IDS: Record<string, string> = {
  play: "100000000000000001",
  games: "100000000000000002",
  help: "100000000000000003",
};

export function slashMention(name: string, sub?: string): string {
  const cid = SLASH_IDS[name];
  if (cid) return `</${name}${sub ? " " + sub : ""}:${cid}>`;
  return `/${name}${sub ? " " + sub : ""}`;
}

export class BotSessionManager {
  private sessions: Map<string, ChannelSession> = new Map();
  private prefix: string;

  constructor(prefix = "!") {
    this.prefix = prefix || "!";
  }

  getOrCreateSession(sessionId: string): ChannelSession {
    let session = this.sessions.get(sessionId);
    if (!session) {
      session = {
        id: sessionId,
        messages: [],
        listeners: new Set(),
        activeAbort: null,
        activeGameName: null,
        textWaiter: null,
        reactionWaiter: null,
      };
      this.sessions.set(sessionId, session);
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        embed: {
          title: "🎮 Discord Games Bot",
          description:
            `**${gameRegistry.size} mini-jeux** disponibles.\n` +
            `Tape \`/help\`, \`/games\`, \`/play <jeu>\` ou \`${this.prefix}play <jeu>\`, ` +
            `ou clique sur un jeu dans le catalogue.`,
          color: "#5865F2",
          footer: `Préfixe : ${this.prefix} • Commandes slash actives`,
        },
        reactions: [],
        timestamp: new Date().toISOString(),
      });
    }
    return session;
  }

  subscribe(sessionId: string, listener: SseListener): () => void {
    const session = this.getOrCreateSession(sessionId);
    session.listeners.add(listener);
    listener("init", {
      messages: session.messages,
      activeGame: session.activeGameName,
      waitingText: Boolean(session.textWaiter),
      prefix: this.prefix,
    });
    return () => {
      session.listeners.delete(listener);
    };
  }

  private emit(session: ChannelSession, event: string, data: unknown): void {
    for (const listener of session.listeners) {
      try {
        listener(event, data);
      } catch {
        // ignore disconnected stream
      }
    }
  }

  private pushMessage(session: ChannelSession, msg: ChannelMessage): void {
    session.messages.push(msg);
    if (session.messages.length > 200) {
      session.messages = session.messages.slice(-200);
    }
    this.emit(session, "message", msg);
  }

  private emitState(session: ChannelSession): void {
    this.emit(session, "state", {
      activeGame: session.activeGameName,
      waitingText: Boolean(session.textWaiter),
      waitingReactionMessageId: session.reactionWaiter?.messageId ?? null,
    });
  }

  stopActiveGame(sessionId: string): void {
    const session = this.getOrCreateSession(sessionId);
    if (session.textWaiter) {
      clearTimeout(session.textWaiter.timer);
      session.textWaiter.resolve(null);
      session.textWaiter = null;
    }
    if (session.reactionWaiter) {
      clearTimeout(session.reactionWaiter.timer);
      session.reactionWaiter.resolve(null);
      session.reactionWaiter = null;
    }
    if (session.activeAbort) {
      session.activeAbort.abort();
      session.activeAbort = null;
    }
    if (session.activeGameName) {
      const stopped = session.activeGameName;
      session.activeGameName = null;
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content: `🛑 Partie de **${stopped}** arrêtée.`,
        reactions: [],
        timestamp: new Date().toISOString(),
      });
    }
    this.emitState(session);
  }

  async handleUserInput(sessionId: string, rawText: string): Promise<void> {
    const session = this.getOrCreateSession(sessionId);
    const text = rawText.trim();
    if (!text) return;

    const userMsg: ChannelMessage = {
      id: crypto.randomUUID(),
      author: "user",
      authorName: "Joueur",
      content: text,
      reactions: [],
      timestamp: new Date().toISOString(),
    };
    this.pushMessage(session, userMsg);

    // Commands always work (and stop an ongoing game if launching a new command)
    const lower = text.toLowerCase();
    const isSlash = text.startsWith("/");
    const isPrefix = text.startsWith(this.prefix);

    if (isSlash || isPrefix) {
      const body = isSlash ? text.slice(1).trim() : text.slice(this.prefix.length).trim();
      const [cmdRaw, ...rest] = body.split(/\s+/);
      const cmd = (cmdRaw ?? "").toLowerCase();
      const arg = rest.join(" ").trim();

      if (cmd === "stop" || cmd === "quit" || cmd === "annuler") {
        this.stopActiveGame(sessionId);
        return;
      }

      if (cmd === "help" || cmd === "aide") {
        if (isSlash) await this.sendSlashHelp(session);
        else await this.sendPrefixHelp(session);
        return;
      }

      if (cmd === "games" || cmd === "jeux" || cmd === "listegames") {
        await this.sendGamesCatalog(session);
        return;
      }

      if (cmd === "play" || cmd === "jouer" || cmd === "game") {
        await this.handlePlayCommand(session, arg);
        return;
      }

      // Check direct game alias like !tictactoe
      const directGame = gameRegistry.get(cmd);
      if (directGame) {
        await this.startGame(session, directGame);
        return;
      }
    }

    // If a game is waiting for text input, deliver it
    if (session.textWaiter) {
      const waiter = session.textWaiter;
      session.textWaiter = null;
      clearTimeout(waiter.timer);
      this.emitState(session);
      waiter.resolve({
        id: userMsg.id,
        content: text,
        authorId: "local-player",
        channelId: session.id,
      });
      return;
    }

    // If a game is waiting for a reaction and user typed 1-4 / emoji
    if (session.reactionWaiter) {
      const numMap: Record<string, string> = {
        "1": "1️⃣",
        "2": "2️⃣",
        "3": "3️⃣",
        "4": "4️⃣",
      };
      const mapped = numMap[lower] ?? text;
      if (session.reactionWaiter.allowedEmojis.includes(mapped)) {
        await this.handleReaction(sessionId, session.reactionWaiter.messageId, mapped);
        return;
      }
    }

    if (isSlash || isPrefix) {
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content: `❓ Commande inconnue. Essaie \`/help\`, \`/games\` ou \`/play <jeu>\`.`,
        reactions: [],
        timestamp: new Date().toISOString(),
      });
    } else {
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content: `💡 Aucune partie en cours. Lance un jeu avec \`/play <jeu>\` ou \`/games\`.`,
        reactions: [],
        timestamp: new Date().toISOString(),
      });
    }
  }

  async handleReaction(sessionId: string, messageId: string, emoji: string): Promise<void> {
    const session = this.getOrCreateSession(sessionId);
    const waiter = session.reactionWaiter;
    if (!waiter || waiter.messageId !== messageId) return;
    if (!waiter.allowedEmojis.includes(emoji)) return;

    session.reactionWaiter = null;
    clearTimeout(waiter.timer);
    const msg = session.messages.find((m) => m.id === messageId);
    if (msg) {
      msg.waitingForReaction = false;
      this.emit(session, "messageUpdate", msg);
    }
    this.emitState(session);
    waiter.resolve(emoji);
  }

  private async sendGamesCatalog(session: ChannelSession): Promise<void> {
    const games = gameRegistry.all;
    const byCat = new Map<string, Game[]>();
    for (const g of games) {
      const list = byCat.get(g.category) ?? [];
      list.push(g);
      byCat.set(g.category, list);
    }
    const fields = Array.from(byCat.entries())
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([cat, items]) => ({
        name: `${cat} (${items.length})`,
        value: items.map((g) => `\`${g.name}\``).join(", "),
        inline: false,
      }));

    this.pushMessage(session, {
      id: crypto.randomUUID(),
      author: "bot",
      authorName: "Games Bot",
      embed: {
        title: "🎮 Catalogue de jeux",
        description:
          `**${games.length} jeux disponibles.**\n` +
          `Jouez avec \`${this.prefix}play <jeu>\` ou \`/play <jeu>\`.`,
        color: "#5865F2",
        fields,
        footer: "Astuce : essayez /play tictactoe ou /play mastermind",
      },
      reactions: [],
      timestamp: new Date().toISOString(),
    });
  }

  private async sendPrefixHelp(session: ChannelSession): Promise<void> {
    const samples = ["tictactoe", "mastermind", "yam", "pendu", "blackjack", "quiz_france"];
    this.pushMessage(session, {
      id: crypto.randomUUID(),
      author: "bot",
      authorName: "Games Bot",
      embed: {
        title: "Comment jouer ?",
        description:
          `• \`${this.prefix}games\` — catalogue complet des jeux\n` +
          `• \`${this.prefix}play <jeu>\` — lance un jeu (ex : \`${this.prefix}play pendu\`)\n` +
          `• \`/play <jeu>\` — idem en commande slash\n` +
          `• \`/stop\` — arrête la partie en cours`,
        color: "#43B581",
        fields: [
          {
            name: "Populaires",
            value: samples.map((s) => `\`${s}\``).join(", "),
            inline: false,
          },
        ],
      },
      reactions: [],
      timestamp: new Date().toISOString(),
    });
  }

  private async sendSlashHelp(session: ChannelSession): Promise<void> {
    const refPlay = slashMention("play", "<jeu>");
    const refGames = slashMention("games");
    const refHelp = slashMention("help");

    const byCat = new Map<string, Game[]>();
    for (const g of gameRegistry.all) {
      const list = byCat.get(g.category) ?? [];
      list.push(g);
      byCat.set(g.category, list);
    }
    const cats = Array.from(byCat.entries())
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([cat, items]) => `${cat} (${items.length})`)
      .join(", ");

    this.pushMessage(session, {
      id: crypto.randomUUID(),
      author: "bot",
      authorName: "Games Bot",
      embed: {
        title: "🎮 Aide — Discord Games Bot",
        description:
          "Bienvenue ! Voici les commandes principales. **Cliquez sur une commande en bleu** pour l'exécuter ou l'insérer dans le chat.",
        color: "#5865F2",
        fields: [
          {
            name: "📖 Commandes principales",
            value:
              `• ${refGames} — liste tous les jeux disponibles\n` +
              `• ${refPlay} — lance un jeu\n` +
              `• ${refHelp} — réaffiche cette aide`,
            inline: false,
          },
          {
            name: "🎯 Exemples de jeux populaires",
            value:
              `• ${refPlay} avec \`tictactoe\` (morpion)\n` +
              `• ${refPlay} avec \`mastermind\`\n` +
              `• ${refPlay} avec \`yam\` (Yams / Yahtzee)\n` +
              `• ${refPlay} avec \`pendu\`\n` +
              `• ${refPlay} avec \`blackjack\`\n` +
              `• ${refPlay} avec \`quiz_france\``,
            inline: false,
          },
          {
            name: "🗂️ Catégories",
            value: `${cats}\n\nAstuce : utilisez ${refGames} pour voir tous les jeux.`,
            inline: false,
          },
        ],
        footer: `${gameRegistry.size} jeux • commandes slash cliquables`,
      },
      reactions: [],
      timestamp: new Date().toISOString(),
    });
  }

  private async handlePlayCommand(session: ChannelSession, gameName: string): Promise<void> {
    if (!gameName) {
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content: `Indique un jeu : \`${this.prefix}play <nom>\`. Voir \`${this.prefix}games\` pour la liste.`,
        reactions: [],
        timestamp: new Date().toISOString(),
      });
      return;
    }
    if (["help", "aide", "?"].includes(gameName.toLowerCase())) {
      await this.sendPrefixHelp(session);
      return;
    }
    const game = gameRegistry.get(gameName);
    if (!game) {
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content: `❌ Jeu \`${gameName}\` introuvable.\nUtilise \`/games\` pour voir le catalogue, ou \`/help\`.`,
        reactions: [],
        timestamp: new Date().toISOString(),
      });
      return;
    }
    await this.startGame(session, game);
  }

  private async startGame(session: ChannelSession, game: Game): Promise<void> {
    if (session.activeAbort) {
      this.stopActiveGame(session.id);
    }

    if (game.requiresMinPlayers && game.minPlayers > 1) {
      this.pushMessage(session, {
        id: crypto.randomUUID(),
        author: "bot",
        authorName: "Games Bot",
        content:
          `🎮 **${game.title}** nécessite ${game.minPlayers} joueurs.\n` +
          "Ce jeu n'est pas encore lancé en salle multijoueur automatique.",
        reactions: [],
        timestamp: new Date().toISOString(),
      });
      return;
    }

    const abortController = new AbortController();
    session.activeAbort = abortController;
    session.activeGameName = game.title;
    this.emitState(session);

    const ctx: GameContext = {
      channelId: session.id,
      authorId: "local-player",
      signal: abortController.signal,
      send: async (payload: string | SendPayload): Promise<SentMessage> => {
        if (abortController.signal.aborted) throw new GameCancelledError();
        const data: SendPayload = typeof payload === "string" ? { content: payload } : payload;
        const msgId = crypto.randomUUID();
        const channelMsg: ChannelMessage = {
          id: msgId,
          author: "bot",
          authorName: "Games Bot",
          content: data.content,
          embed: data.embed,
          reactions: [],
          timestamp: new Date().toISOString(),
        };
        this.pushMessage(session, channelMsg);
        return {
          id: msgId,
          content: data.content,
          embed: data.embed,
          reactions: channelMsg.reactions,
          addReaction: async (emoji: string) => {
            if (!channelMsg.reactions.includes(emoji)) {
              channelMsg.reactions.push(emoji);
              this.emit(session, "messageUpdate", channelMsg);
            }
          },
          delete: async () => {
            session.messages = session.messages.filter((m) => m.id !== msgId);
            this.emit(session, "messageDelete", { id: msgId });
          },
        };
      },
      waitText: (timeoutSec = 30) => {
        if (abortController.signal.aborted) return Promise.resolve(null);
        return new Promise((resolve) => {
          const timer = setTimeout(() => {
            if (session.textWaiter?.resolve === resolve) {
              session.textWaiter = null;
              this.emitState(session);
              resolve(null);
            }
          }, timeoutSec * 1000);
          session.textWaiter = { resolve, timer };
          this.emitState(session);
        });
      },
      waitReaction: async (message: SentMessage, reactions: string[], timeoutSec = 30) => {
        if (abortController.signal.aborted) return null;
        const channelMsg = session.messages.find((m) => m.id === message.id);
        if (channelMsg) {
          for (const r of reactions) {
            if (!channelMsg.reactions.includes(r)) channelMsg.reactions.push(r);
          }
          channelMsg.waitingForReaction = true;
          this.emit(session, "messageUpdate", channelMsg);
        }
        return new Promise((resolve) => {
          const timer = setTimeout(() => {
            if (session.reactionWaiter?.resolve === resolve) {
              session.reactionWaiter = null;
              if (channelMsg) {
                channelMsg.waitingForReaction = false;
                this.emit(session, "messageUpdate", channelMsg);
              }
              this.emitState(session);
              resolve(null);
            }
          }, timeoutSec * 1000);
          session.reactionWaiter = {
            messageId: message.id,
            allowedEmojis: reactions,
            resolve,
            timer,
          };
          this.emitState(session);
        });
      },
      waitForReaction: async () => false,
    };

    try {
      await game.play(ctx);
    } catch (err) {
      if (!(err instanceof GameCancelledError)) {
        const message = err instanceof Error ? err.message : String(err);
        this.pushMessage(session, {
          id: crypto.randomUUID(),
          author: "bot",
          authorName: "Games Bot",
          content: `❌ Une erreur est survenue pendant le jeu : \`${message}\``,
          reactions: [],
          timestamp: new Date().toISOString(),
        });
      }
    } finally {
      if (session.activeAbort === abortController) {
        session.activeAbort = null;
        session.activeGameName = null;
        session.textWaiter = null;
        session.reactionWaiter = null;
        this.emitState(session);
      }
    }
  }
}
