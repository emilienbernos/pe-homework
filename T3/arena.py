"""L'arène : fait jouer des bots, sans fenêtre, sur des graines fixes.

    uv run arena.py bot                  solo : combien de fruits mange votre bot ?
    uv run arena.py bot hasard           duel : votre bot contre hasard.py
    uv run arena.py bot tout_droit -n 50 sur 50 graines (20 par défaut)

En duel, chaque graine est jouée deux fois, les bots changeant de côté.
Un bot qui met plus de BUDGET secondes à répondre va tout droit pour ce tour.
Pour regarder une partie : uv run render.py bot hasard --graine 3
"""

import argparse
import importlib
import time

from game import DIRECTIONS, State, is_over, new_game, step, winner

BUDGET = 0.1  # secondes par coup
late = {}  # nom du bot → nombre de coups joués hors budget


def load(name: str):
    """Le module d'un bot, par son nom de fichier (`bot` ou `bot.py`)."""
    return importlib.import_module(name.removesuffix(".py"))


def play(bots, seed: int) -> State:
    """Joue une partie jusqu'au bout ; renvoie l'état final."""
    state = new_game(seed, players=len(bots))
    while not is_over(state):
        moves = []
        for me, bot in enumerate(bots):
            start = time.perf_counter()
            move = bot.move(state, me)
            if time.perf_counter() - start > BUDGET:
                late[bot.__name__] = late.get(bot.__name__, 0) + 1
                move = state.snakes[me].direction
            elif move not in DIRECTIONS:
                move = state.snakes[me].direction
            moves.append(move)
        state = step(state, tuple(moves))
    return state


def solo(name: str, seeds: range) -> None:
    bot = load(name)
    fruits = []
    deaths = 0
    for seed in seeds:
        end = play([bot], seed)
        fruits.append(len(end.snakes[0].body) - 3)
        cause = "temps écoulé" if end.snakes[0].alive else f"mort au tour {end.turn}"
        deaths += not end.snakes[0].alive
        print(f"graine {seed:3} : {fruits[-1]:3} fruits ({cause})")
    print(f"{name} : {sum(fruits) / len(fruits):.1f} fruits en moyenne, {deaths} morts")
    report_late()


def duel(name0: str, name1: str, seeds: range) -> None:
    bots = load(name0), load(name1)
    wins = [0, 0]
    draws = 0
    for seed in seeds:
        for swap in (False, True):
            order = (1, 0) if swap else (0, 1)  # order[i] : le bot qui joue le serpent i
            end = play([bots[order[0]], bots[order[1]]], seed)
            w = winner(end)
            if w is None:
                draws += 1
            else:
                wins[order[w]] += 1
    total = 2 * len(seeds)
    print(f"{name0} : {wins[0]} victoires, {name1} : {wins[1]}, nuls : {draws} (sur {total})")
    report_late()


def report_late() -> None:
    for name, n in late.items():
        print(f"⚠️ {name} : {n} coups hors budget ({BUDGET} s), joués tout droit")


def main() -> None:
    ap = argparse.ArgumentParser(description="L'arène du tournoi de bots Snake.")
    ap.add_argument("bots", nargs="+", help="un bot (solo) ou deux (duel)")
    ap.add_argument("-n", type=int, default=20, help="nombre de graines")
    args = ap.parse_args()
    seeds = range(args.n)
    if len(args.bots) == 1:
        solo(args.bots[0], seeds)
    else:
        duel(args.bots[0], args.bots[1], seeds)


if __name__ == "__main__":
    main()
