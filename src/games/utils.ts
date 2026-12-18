import { GameCancelledError, GameContext, IncomingMessage, SentMessage } from "./base.js";

export const REACTIONS_YES_NO = ["✅", "❌"] as const;
export const REACTIONS_NUM = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣"] as const;

export async function waitReaction(
  ctx: GameContext,
  message: SentMessage,
  reactions: string[],
  timeoutSec = 30
): Promise<string | null> {
  return ctx.waitReaction(message, reactions, timeoutSec);
}

export async function waitText(
  ctx: GameContext,
  timeoutSec = 30
): Promise<IncomingMessage | null> {
  return ctx.waitText(timeoutSec);
}

export async function askYesNo(
  ctx: GameContext,
  question: string,
  timeoutSec = 30
): Promise<boolean | null> {
  const msg = await ctx.send(question);
  const res = await waitReaction(ctx, msg, [...REACTIONS_YES_NO], timeoutSec);
  try {
    await msg.delete();
  } catch {
    // ignore
  }
  if (res === null) return null;
  return res === "✅";
}

export function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new GameCancelledError());
      return;
    }
    const timer = setTimeout(() => {
      signal?.removeEventListener("abort", onAbort);
      resolve();
    }, ms);
    const onAbort = () => {
      clearTimeout(timer);
      reject(new GameCancelledError());
    };
    signal?.addEventListener("abort", onAbort, { once: true });
  });
}

export function randomInt(min: number, max: number): number {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

export function randomChoice<T>(arr: readonly T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

export function shuffle<T>(arr: readonly T[]): T[] {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export function randomSample<T>(arr: readonly T[], k: number): T[] {
  return shuffle(arr).slice(0, k);
}

export function normalizeText(s: string): string {
  return s
    .toLowerCase()
    .replace(/[éèêë]/g, "e")
    .replace(/[àâ]/g, "a")
    .replace(/[îï]/g, "i")
    .replace(/[ôö]/g, "o")
    .replace(/[ûùü]/g, "u")
    .replace(/ç/g, "c")
    .trim();
}
