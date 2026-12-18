import { Game } from "./base.js";

export class GameRegistry {
  private games: Map<string, Game> = new Map();
  private byCategoryMap: Map<string, Game[]> = new Map();

  register(game: Game): Game {
    const key = game.name;
    this.games.set(key, game);
    const list = this.byCategoryMap.get(game.category) ?? [];
    list.push(game);
    this.byCategoryMap.set(game.category, list);
    return game;
  }

  get(name: string): Game | null {
    const normalized = name.trim().toLowerCase().replace(/\s+/g, "");
    const direct = this.games.get(normalized);
    if (direct) return direct;
    for (const game of this.games.values()) {
      if (game.matches(normalized)) return game;
    }
    return null;
  }

  get all(): Game[] {
    return Array.from(this.games.values());
  }

  get categories(): string[] {
    return Array.from(this.byCategoryMap.keys());
  }

  byCategory(category: string): Game[] {
    return this.byCategoryMap.get(category) ?? [];
  }

  get size(): number {
    return this.games.size;
  }
}

export const gameRegistry = new GameRegistry();
