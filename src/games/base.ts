export interface EmbedField {
  name: string;
  value: string;
  inline?: boolean;
}

export interface EmbedData {
  title?: string;
  description?: string;
  color?: string;
  fields?: EmbedField[];
  footer?: string;
}

export interface SentMessage {
  id: string;
  content?: string;
  embed?: EmbedData;
  reactions: string[];
  addReaction: (emoji: string) => Promise<void>;
  delete: () => Promise<void>;
}

export interface IncomingMessage {
  id: string;
  content: string;
  authorId: string;
  channelId: string;
}

export interface SendPayload {
  content?: string;
  embed?: EmbedData;
}

export interface GameContext {
  channelId: string;
  authorId: string;
  signal: AbortSignal;
  send: (payload: string | SendPayload) => Promise<SentMessage>;
  waitText: (timeoutSec?: number) => Promise<IncomingMessage | null>;
  waitReaction: (
    message: SentMessage,
    reactions: string[],
    timeoutSec?: number
  ) => Promise<string | null>;
  waitForReaction: (
    emoji: string,
    timeoutSec?: number
  ) => Promise<boolean>;
}

export class GameError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "GameError";
  }
}

export class GameCancelledError extends Error {
  constructor() {
    super("Partie interrompue.");
    this.name = "GameCancelledError";
  }
}

export type GamePlayFn = (ctx: GameContext) => Promise<void>;

export interface GameConfig {
  name: string;
  title: string;
  category: string;
  description: string;
  play: GamePlayFn;
  minPlayers?: number;
  maxPlayers?: number;
  aliases?: string[];
  duration?: string;
  requiresMinPlayers?: boolean;
}

export class Game {
  name: string;
  title: string;
  category: string;
  description: string;
  play: GamePlayFn;
  minPlayers: number;
  maxPlayers: number;
  aliases: string[];
  duration: string;
  requiresMinPlayers: boolean;

  constructor(config: GameConfig) {
    this.name = config.name;
    this.title = config.title;
    this.category = config.category;
    this.description = config.description;
    this.play = config.play;
    this.minPlayers = config.minPlayers ?? 1;
    this.maxPlayers = config.maxPlayers ?? 1;
    this.aliases = config.aliases ?? [];
    this.duration = config.duration ?? "court";
    this.requiresMinPlayers = config.requiresMinPlayers ?? true;
  }

  matches(command: string): boolean {
    const normalized = command.trim().toLowerCase().replace(/\s+/g, "");
    if (normalized === this.name) return true;
    for (const a of this.aliases) {
      if (normalized === a.replace(/\s+/g, "").toLowerCase()) {
        return true;
      }
    }
    return false;
  }

  get commandName(): string {
    return this.name.replace(/\s+/g, "_");
  }
}

export function embedFor(
  game: Game,
  description: string,
  extra: Partial<EmbedData> = {}
): EmbedData {
  return {
    title: `🎮 ${game.title}`,
    description,
    color: "#5865F2",
    footer: `${game.category} · ${game.duration}`,
    ...extra,
  };
}
