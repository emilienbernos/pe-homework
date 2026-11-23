"""L'affichage : le seul fichier qui importe pygame.

    uv run render.py                       vous (flèches) contre hasard.py
    uv run render.py vous bot              vous contre votre bot
    uv run render.py bot hasard            à regarder : votre bot contre hasard.py
    uv run render.py bot hasard --graine 3 la partie n° 3 de l'arène
    uv run render.py vous --solo           seul sur le plateau

Le serpent 0 est vert, à gauche ; le serpent 1 est bleu, à droite.
"""

import argparse

import pygame as pg

from arena import load
from game import DOWN, LEFT, RIGHT, UP, X, Y, is_over, new_game, step, winner

W, H = 30, 30  # pixels par case
LIGHT, DARK = (240, 240, 240), (220, 220, 220)
COLORS = [((110, 150, 0), (60, 90, 0)), ((40, 110, 200), (20, 60, 130))]  # (corps, tête)
FRUIT_COLOR = (200, 20, 20)
KEYS = {pg.K_UP: UP, pg.K_DOWN: DOWN, pg.K_LEFT: LEFT, pg.K_RIGHT: RIGHT}


def draw_tile(screen, tile, color):
    x, y = tile
    pg.draw.rect(screen, color, pg.Rect(x * W, y * H, W, H))


def draw(screen, state):
    screen.fill(LIGHT)
    for x in range(X):
        for y in range(Y):
            if (x + y) % 2:
                draw_tile(screen, (x, y), DARK)
    draw_tile(screen, state.fruit, FRUIT_COLOR)
    for snake, (body, head) in zip(state.snakes, COLORS):
        for tile in snake.body[:-1]:
            draw_tile(screen, tile, body)
        draw_tile(screen, snake.head(), head if snake.alive else (0, 0, 0))


def main():
    ap = argparse.ArgumentParser(description="Regarder (ou jouer) une partie.")
    ap.add_argument("players", nargs="*", default=["vous", "hasard"], help="« vous » ou un bot")
    ap.add_argument("--solo", action="store_true", help="un seul serpent")
    ap.add_argument("--graine", type=int, default=0)
    ap.add_argument("--fps", type=int, default=None)
    args = ap.parse_args()
    players = args.players[:1] if args.solo else (args.players + ["hasard"])[:2]
    bots = [None if p == "vous" else load(p) for p in players]
    fps = args.fps or (8 if None in bots else 15)

    pg.init()
    screen = pg.display.set_mode((X * W, Y * H))
    clock = pg.time.Clock()
    state = new_game(args.graine, players=len(bots))
    wanted = state.snakes[0].direction  # la dernière flèche tapée

    running = True
    while running and not is_over(state):
        clock.tick(fps)
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_q):
                running = False
            elif event.type == pg.KEYDOWN and event.key in KEYS:
                wanted = KEYS[event.key]  # on note l'intention ; step l'appliquera
        moves = tuple(wanted if bot is None else bot.move(state, me) for me, bot in enumerate(bots))
        state = step(state, moves)  # un seul changement d'état par tour
        draw(screen, state)
        scores = " – ".join(f"{p} : {len(s.body)}" for p, s in zip(players, state.snakes))
        pg.display.set_caption(f"tour {state.turn} · {scores}")
        pg.display.update()

    if len(bots) == 2 and is_over(state):
        w = winner(state)
        print("match nul" if w is None else f"{players[w]} gagne", f"au tour {state.turn}")
    else:
        print(f"score : {len(state.snakes[0].body)}, tour {state.turn}")
    while running:  # on laisse voir la fin, jusqu'à fermeture
        event = pg.event.wait()
        running = not (event.type == pg.QUIT or event.type == pg.KEYDOWN)
    pg.quit()


if __name__ == "__main__":
    main()
