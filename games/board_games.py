"""Jeux de plateau (contre le bot ou à deux)."""

from __future__ import annotations

import random
from typing import List, Optional

import discord

import games.utils as utils
from games.base import Game, GameError
from games.registry import game_registry

# ---------------------------------------------------------------------------
# MORPION / TIC-TAC-TOE
# ---------------------------------------------------------------------------


def _tictactoe_board(cells) -> str:
    rows = []
    for i in range(0, 9, 3):
        rows.append(
            "  "
            + " ║ ".join(str(cells[i + j] if cells[i + j] else i + j + 1) for j in range(3))
        )
    return " ═══╬═══╬═══ \n".join(rows)


def _ttt_winner(cells) -> Optional[str]:
    lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]
    for a, b, c in lines:
        if cells[a] and cells[a] == cells[b] == cells[c]:
            return cells[a]
    return None


def _ttt_ai(cells, bot_piece) -> int:
    opp = "X" if bot_piece == "O" else "O"
    # 1. Gagner
    for i in range(9):
        if not cells[i]:
            cells[i] = bot_piece
            if _ttt_winner(cells) == bot_piece:
                cells[i] = None
                return i
            cells[i] = None
    # 2. Bloquer
    for i in range(9):
        if not cells[i]:
            cells[i] = opp
            if _ttt_winner(cells) == opp:
                cells[i] = None
                return i
            cells[i] = None
    # 3. Centre puis coins puis bords
    pref = [4, 0, 2, 6, 8, 1, 3, 5, 7]
    for i in pref:
        if not cells[i]:
            return i
    return -1


async def play_tictactoe(ctx):
    cells = [None] * 9
    human_piece = random.choice(["X", "O"])
    bot_piece = "O" if human_piece == "X" else "X"
    turn = "X"
    starter_note = f"Tu joues **{human_piece}**, je joue **{bot_piece}**."
    if random.random() < 0.5:
        starter_note += "\nJe commence !"
    else:
        starter_note += "\nTu commences !"

    msg = await ctx.send(f"🎮 **Morpion**\n{starter_note}\n```\n{_tictactoe_board(cells)}\n```")
    # bot data
    ctx.bot._game_cache[ctx.channel.id] = {"cells": cells, "turn": turn, "human": human_piece, "bot": bot_piece}

    # Messages suivants gérés par une boucle dans la même commande
    moves = 0
    while True:
        cells, turn, human = cells, turn, human_piece
        if turn == human:
            # attente d'un coup
            move_msg = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if move_msg is None:
                return await ctx.send("⏱️ Temps écoulé, partie annulée.")
            try:
                pos = int(move_msg.content.strip()) - 1
                if pos < 0 or pos > 8 or cells[pos] is not None:
                    raise ValueError
            except ValueError:
                await ctx.send("❌ Coup invalide. Envoie un chiffre de 1 à 9 (case libre).")
                continue
            cells[pos] = human
        else:
            await asyncio_sleep(0.8)
            pos = _ttt_ai(cells, bot_piece)
            if pos < 0:
                break
            cells[pos] = bot_piece

        moves += 1
        win = _ttt_winner(cells)
        full = all(cells)
        board_str = f"\n```\n{_tictactoe_board(cells)}\n```"
        await ctx.send(board_str)

        if win:
            if win == human:
                return await ctx.send("🎉 **Tu as gagné !** Bien joué.")
            return await ctx.send("🤖 J'ai gagné ! Une revanche ?")
        if full:
            return await ctx.send("🤝 **Égalité !**")

        turn = "O" if turn == "X" else "X"

        if turn == bot_piece and not win and not full:
            continue


async def asyncio_sleep(t):
    import asyncio

    await asyncio.sleep(t)


# ---------------------------------------------------------------------------
# PUISSANCE 4 (contre le bot, version simplifiée colonnes)
# ---------------------------------------------------------------------------

ROWS, COLS = 6, 7


def _p4_board(grid) -> str:
    lines = []
    for r in range(ROWS):
        lines.append("| " + " | ".join(grid[r][c] if grid[r][c] else "·" for c in range(COLS)) + " |")
    lines.append("  " + "   ".join(str(c + 1) for c in range(COLS)))
    return "\n".join(lines)


def _p4_drop(grid, col, piece) -> bool:
    for r in range(ROWS - 1, -1, -1):
        if not grid[r][col]:
            grid[r][col] = piece
            return True
    return False


def _p4_winner(grid) -> Optional[str]:
    for r in range(ROWS):
        for c in range(COLS):
            piece = grid[r][c]
            if not piece:
                continue
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                line = [grid[r + i * dr][c + i * dc] for i in range(4)
                        if 0 <= r + i * dr < ROWS and 0 <= c + i * dc < COLS]
                if len(line) == 4 and all(x == piece for x in line):
                    return piece
    return None


def _p4_best_col(grid, piece) -> int:
    opp = "X" if piece == "O" else "O"
    # win
    for col in range(COLS):
        test = [row[:] for row in grid]
        if _p4_drop(test, col, piece) and _p4_winner(test) == piece:
            return col
    # block
    for col in range(COLS):
        test = [row[:] for row in grid]
        if _p4_drop(test, col, opp) and _p4_winner(test) == opp:
            return col
    # center prefer
    for col in (3, 2, 4, 1, 5, 0, 6):
        if not grid[0][col]:
            return col
    return 0


async def play_puissance4(ctx):
    grid = [[""] * COLS for _ in range(ROWS)]
    human = random.choice(["🔴", "🟡"])
    bot = "🟡" if human == "🔴" else "🔴"
    await ctx.send(
        f"🧩 **Puissance 4**\nTu joues {human}, je joue {bot}.\n"
        f"Envoie un numéro de colonne (1-7) pour jouer.\n```\n{_p4_board(grid)}\n```"
    )
    for _ in range(42):
        if _ % 2 == 0:
            move_msg = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if move_msg is None:
                return await ctx.send("⏱️ Temps écoulé.")
            try:
                col = int(move_msg.content.strip()) - 1
                if col < 0 or col >= COLS:
                    raise ValueError
            except ValueError:
                await ctx.send("❌ Envoie un numéro de colonne entre 1 et 7.")
                continue
            if not _p4_drop(grid, col, human):
                await ctx.send("❌ Colonne pleine !")
                continue
        else:
            await asyncio_sleep(0.9)
            col = _p4_best_col(grid, bot)
            _p4_drop(grid, col, bot)

        await ctx.send(f"```\n{_p4_board(grid)}\n```")
        win = _p4_winner(grid)
        if win:
            if win == human:
                return await ctx.send("🎉 Tu gagnes ! Chapeau.")
            return await ctx.send("🤖 J'ai gagné !")
        if all(all(row) for row in grid):
            return await ctx.send("🤝 Match nul !")


# ---------------------------------------------------------------------------
# GO-MOKU (5 alignés, grille 9x9)
# ---------------------------------------------------------------------------

GM_N = 9


def _gomoku_board(grid) -> str:
    hdr = "   " + " ".join(str(c % 10) for c in range(GM_N))
    lines = [hdr]
    for r in range(GM_N):
        lines.append(f"{r:2d} " + " ".join(grid[r][c] or "·" for c in range(GM_N)))
    return "\n".join(lines)


def _gomoku_winner(grid, r, c) -> bool:
    piece = grid[r][c]
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        count = 1
        for s in (1, -1):
            rr, cc = r + dr * s, c + dc * s
            while 0 <= rr < GM_N and 0 <= cc < GM_N and grid[rr][cc] == piece:
                count += 1
                rr += dr * s
                cc += dc * s
        if count >= 5:
            return True
    return False


def _gomoku_ai(grid, bot_piece) -> tuple:
    opp = "X" if bot_piece == "O" else "O"
    best, best_score = None, -1
    for r in range(GM_N):
        for c in range(GM_N):
            if grid[r][c]:
                continue
            score = random.random() * 0.5
            for piece in (bot_piece, opp):
                grid[r][c] = piece
                if _gomoku_winner(grid, r, c):
                    score += 100 if piece == bot_piece else 80
                # voisins
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        rr, cc = r + dr, c + dc
                        if 0 <= rr < GM_N and 0 <= cc < GM_N and grid[rr][cc] == piece:
                            score += 3
                grid[r][c] = None
            if score > best_score:
                best_score, best = score, (r, c)
    return best or (GM_N // 2, GM_N // 2)


async def play_gomoku(ctx):
    grid = [[""] * GM_N for _ in range(GM_N)]
    human = random.choice(["X", "O"])
    bot = "O" if human == "X" else "X"
    await ctx.send(
        f"⚫ **Gomoku** (5 alignés)\nTu joues {human}, je joue {bot}.\n"
        f"Envoie `ligne,colonne` (ex : `4,4`, indices 0-8).\n```\n{_gomoku_board(grid)}\n```"
    )
    for move in range(81):
        if move % 2 == 0:
            m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
            if m is None:
                return await ctx.send("⏱️ Temps écoulé.")
            try:
                parts = m.content.replace(" ", "").split(",")
                r, c = int(parts[0]), int(parts[1])
                if not (0 <= r < GM_N and 0 <= c < GM_N):
                    raise ValueError
            except (ValueError, IndexError):
                await ctx.send("❌ Format : `ligne,colonne` (ex : `4,4`).")
                continue
            if grid[r][c]:
                await ctx.send("❌ Case occupée !")
                continue
            grid[r][c] = human
        else:
            await asyncio_sleep(0.8)
            r, c = _gomoku_ai(grid, bot)
            grid[r][c] = bot
        await ctx.send(f"```\n{_gomoku_board(grid)}\n```")
        if _gomoku_winner(grid, r, c):
            if move % 2 == 0:
                return await ctx.send("🎉 Tu gagnes, 5 alignés !")
            return await ctx.send("🤖 J'ai aligné 5 jetons !")
    await ctx.send("🤝 Égalité, grille pleine !")


# ---------------------------------------------------------------------------
# JEUX POUR-DIS / COMPTE SIMPLE
# ---------------------------------------------------------------------------

async def play_allumettes(ctx):
    n = random.randint(15, 25)
    await ctx.send(
        f"🔥 **Allumettes**\nIl y a **{n}** allumettes. Chacun retire 1 à 3.\n"
        "Celui qui prend la dernière perd. Envoie un nombre (1-3).\n"
        f"`{'|' * min(n, 40)}`"
    )
    while n > 0:
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            take = int(m.content.strip())
        except ValueError:
            await ctx.send("❌ Envoie un nombre entre 1 et 3.")
            continue
        if not 1 <= take <= 3 or take > n:
            await ctx.send("❌ Choisis un nombre entre 1 et 3 (et ≤ restant).")
            continue
        n -= take
        if n <= 0:
            return await ctx.send("💀 Tu as pris la dernière allumette : **tu perds !**")
        bot_take = (n - 1) % 4
        if bot_take == 0:
            bot_take = 1
        bot_take = min(bot_take, n)
        n -= bot_take
        await ctx.send(f"🤖 Je retire **{bot_take}** allumette(s). Il en reste **{n}**.\n`{'|' * min(n, 40)}`")
        if n <= 0:
            return await ctx.send("🏆 J'ai pris la dernière, **tu gagnes !**")


# ---------------------------------------------------------------------------
# BATAILLE NAVALE (mini 5x5, contre le bot)
# ---------------------------------------------------------------------------

BN_N = 5


def _bn_board_grid(grid, reveal=False) -> str:
    rows = ["   " + " ".join(str(c) for c in range(BN_N))]
    for r in range(BN_N):
        line = f"{r}  "
        for c in range(BN_N):
            cell = grid[r][c]
            if cell == "B":
                line += "B " if reveal else "· "
            elif cell == "X":
                line += "💥 "
            elif cell == "M":
                line += "· "
            else:
                line += "· "
        rows.append(line)
    return "\n".join(rows)


async def play_bataille_navale(ctx):
    # grille du bot
    bot_grid = [[""] * BN_N for _ in range(BN_N)]
    ships = 3
    placed = 0
    while placed < ships:
        r, c = random.randrange(BN_N), random.randrange(BN_N)
        if not bot_grid[r][c]:
            bot_grid[r][c] = "B"
            placed += 1
    player_ships = 3
    my_grid = [[""] * BN_N for _ in range(BN_N)]
    await ctx.send(
        f"⚓ **Bataille navale** (mini)\nLe bot cache {ships} navires. "
        f"Couler ses {ships} navires avant qu'il ne coule les tiens.\n"
        f"Envoie `ligne,colonne` (0-4). Ta grille :\n```\n{_bn_board_grid(my_grid)}\n```"
    )
    bot_hits = 0
    player_hits = 0
    while bot_hits < ships and player_hits < ships:
        # joueur tire
        m = await utils.wait_text(ctx, timeout=45, allowed=[ctx.author.id])
        if m is None:
            return await ctx.send("⏱️ Temps écoulé.")
        try:
            parts = m.content.replace(" ", "").split(",")
            r, c = int(parts[0]), int(parts[1])
        except (ValueError, IndexError):
            await ctx.send("❌ Format : `ligne,colonne`.")
            continue
        if not (0 <= r < BN_N and 0 <= c < BN_N):
            await ctx.send("❌ Coordonnées hors grille (0-4).")
            continue
        if bot_grid[r][c] == "B":
            bot_grid[r][c] = "X"
            bot_hits += 1
            await ctx.send("🎯 **Touché !**")
        else:
            await ctx.send("💨 Raté.")
        # bot tire
        while True:
            br, bc = random.randrange(BN_N), random.randrange(BN_N)
            if not my_grid[br][bc]:
                break
        if my_grid[br][bc] == "":
            # On simule la cible du bot
            my_grid[br][bc] = "X"
            player_hits += 1
            await ctx.send(f"💥 Le bot t'a **touché** en ({br},{bc}) !")
        else:
            my_grid[br][bc] = "M"
            await ctx.send("🤖 Le bot a raté son tir.")
        await ctx.send(f"Grille bot (révélée fin de tour) :\n```\n{_bn_board_grid(bot_grid, reveal=True)}\n```")

    if player_hits >= ships:
        await ctx.send("🏆 Tu as coulé tous les navires ennemis ! Tu gagnes.")
    else:
        await ctx.send("⚓ Mes navires ont coulé les tiens. Je gagne !")


# ---------------------------------------------------------------------------
# Enregistrement
# ---------------------------------------------------------------------------

_board_games = [
    Game(
        name="tictactoe",
        title="Morpion",
        category="Plateau",
        description="Morpion contre le bot (X/O, cases 1-9).",
        play=play_tictactoe,
        aliases=["tictac", "morpion", "tic_tac_toe"],
        duration="1-2 min",
    ),
    Game(
        name="puissance4",
        title="Puissance 4",
        category="Plateau",
        description="Alignez 4 jetons contre le bot (colonnes 1-7).",
        play=play_puissance4,
        aliases=["p4", "puissance_4", "connect4"],
        duration="2-3 min",
    ),
    Game(
        name="gomoku",
        title="Gomoku",
        category="Plateau",
        description="Alignez 5 jetons sur une grille 9x9 contre le bot.",
        play=play_gomoku,
        aliases=["5_alignes", "gomuko"],
        duration="3-5 min",
    ),
    Game(
        name="allumettes",
        title="Allumettes",
        category="Plateau",
        description="Retirez 1 à 3 allumettes ; celui qui prend la dernière perd.",
        play=play_allumettes,
        aliases=["nim", "alumettes"],
        duration="1 min",
    ),
    Game(
        name="bataille_navale",
        title="Bataille navale",
        category="Plateau",
        description="Mini-bataille navale 5x5 contre le bot (2 navires).",
        play=play_bataille_navale,
        aliases=["navale", "bataille"],
        duration="3-4 min",
    ),
]

for g in _board_games:
    game_registry.register(g)
