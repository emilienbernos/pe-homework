"""Le plus simple des adversaires : il va tout droit, jusqu'au mur."""

from game import Direction, State


def move(state: State, me: int) -> Direction:
    return state.snakes[me].direction
