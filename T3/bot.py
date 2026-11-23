"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : (vos deux noms ici : Emilien Bernos, Adam Pucci)

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque   #(pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step 
from itertools import product


def _survives(state: State, me: int, moves: tuple[Direction, ...]) -> bool:
    """Vrai si mon serpent est encore vivant après avoir joué `moves`."""
    return step(state, moves).snakes[me].alive

def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    mine = state.snakes[me]
    result = []
    for d in DIRECTIONS:
        if is_reverse(d, mine.direction):
            continue
        moves = tuple(d if i == me else s.direction for i, s in enumerate(state.snakes))
        if _survives(state, me, moves):
            result.append(d)
    return result


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    mine = state.snakes[me]
    others = [i for i in range(len(state.snakes)) if i != me]
    result = []
    for d in DIRECTIONS:
        if is_reverse(d, mine.direction):
            continue
        ok = True
        # toutes les combinaisons de coups des autres serpents (une seule en solo)
        for replies in product(DIRECTIONS, repeat=len(others)):
            moves = [d] * len(state.snakes)
            for i, r in zip(others, replies):
                moves[i] = r
            if not _survives(state, me, tuple(moves)):
                ok = False
                break
        if ok:
            result.append(d)
    return result


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result



def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        for _, nxt in neighbours(state, tile):
            if nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist

def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    if start == goal:
        return None
    # pour chaque case atteinte, on retient la première direction empruntée
    first: dict[Tile, Direction] = {}
    seen = {start}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        for d, nxt in neighbours(state, tile):
            if nxt in seen:
                continue
            seen.add(nxt)
            first[nxt] = first[tile] if tile != start else d
            if nxt == goal:
                return first[nxt]
            queue.append(nxt)
    return None

def _has_exit(state: State, me: int, d: Direction) -> bool:
    """Vrai si, après le coup d, il me restera un coup sûr quoi que fasse l'autre."""
    others = [i for i in range(len(state.snakes)) if i != me]
    for replies in product(DIRECTIONS, repeat=len(others)):
        moves = [d] * len(state.snakes)
        for i, r in zip(others, replies):
            moves[i] = r
        nxt = step(state, tuple(moves))
        if not nxt.snakes[me].alive:
            return False
        if not sure_moves(nxt, me):
            return False
    return True

def move(state: State, me: int) -> Direction:
    mine = state.snakes[me]

    # Étape 7 : les coups sûrs d'abord, ceux de safe_moves à défaut.
    candidates = sure_moves(state, me) or safe_moves(state, me)
    if not candidates:
        return mine.direction  # tout est perdu : autant aller tout droit

    # Un tour de plus : on écarte les coups qui nous laissent sans issue sûre.
    candidates = [d for d in candidates if _has_exit(state, me, d)] or candidates

    # Étape 6 : vers le fruit par le plus court chemin, si ce coup est permis.
    toward = first_step(state, mine.head(), state.fruit)
    if toward in candidates:
        return toward

    # Sinon : parmi les coups permis, celui qui arrive le plus près du fruit.
    from_fruit = distances(state, state.fruit)
    head = mine.head()
    
    def cost(d: Direction) -> int:
        nxt = (head[0] + d[0], head[1] + d[1])
        return from_fruit.get(nxt, 10**9)

    return min(candidates, key=cost)
