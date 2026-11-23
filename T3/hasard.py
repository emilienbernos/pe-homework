"""Un adversaire : il va au hasard, en évitant seulement de mourir au coup suivant.

Son hasard est fixé par la graine et le tour, comme les fruits : une partie
rejouée est toujours la même.
"""

import random

from game import DIRECTIONS, Direction, State, in_scope, is_reverse, next_head


def move(state: State, me: int) -> Direction:
    snake = state.snakes[me]
    occupied = {tile for s in state.snakes for tile in s.body}
    ok = [
        d
        for d in DIRECTIONS
        if not is_reverse(d, snake.direction)
        and in_scope(next_head(snake, d))
        and next_head(snake, d) not in occupied
    ]
    rng = random.Random(state.seed * 7 + state.turn * 13 + me)
    return rng.choice(ok) if ok else snake.direction
