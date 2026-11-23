"""Les tests du cœur du jeu. Lancez-les avec : uv run pytest

Au début, presque tout est rouge : c'est normal. Chaque étape de l'énoncé
fait passer quelques tests au vert.
"""

import subprocess
import sys
from dataclasses import FrozenInstanceError

import pytest

from game import DOWN, LEFT, RIGHT, UP, Snake, State, X, new_game, step, winner

# --- étape 0 : un état figé, et des imports sans pygame -----------------------


def test_game_et_bot_n_importent_pas_pygame():
    # Un autre Python, tout neuf : on regarde ce qu'importer game et bot a chargé.
    code = "import sys, game, bot, arena; assert 'pygame' not in sys.modules"
    subprocess.run([sys.executable, "-c", code], check=True)


def test_etat_fige():
    state = new_game(1)
    with pytest.raises(FrozenInstanceError):
        state.fruit = (0, 0)


def test_etats_egaux_par_le_contenu():
    assert new_game(1) == new_game(1)
    assert new_game(1) is not new_game(1)


# --- étape 1 : un serpent seul -------------------------------------------------


def solo(body, direction, fruit=(0, 0)):
    return State((Snake(body, direction),), fruit)


def test_step_avance_d_une_case():
    state = solo(((1, 5), (2, 5), (3, 5)), RIGHT)
    after = step(state, (RIGHT,))
    assert after.snakes[0].body == ((2, 5), (3, 5), (4, 5))
    assert after.snakes[0].alive
    assert after.turn == 1


def test_step_ne_modifie_pas_l_etat():
    state = solo(((1, 5), (2, 5), (3, 5)), RIGHT)
    copy = solo(((1, 5), (2, 5), (3, 5)), RIGHT)
    step(state, (UP,))
    assert state == copy


def test_step_tourne():
    after = step(solo(((1, 5), (2, 5), (3, 5)), RIGHT), (UP,))
    assert after.snakes[0].body[-1] == (3, 4)
    assert after.snakes[0].direction == UP


def test_step_mange_le_fruit():
    after = step(solo(((1, 5), (2, 5), (3, 5)), RIGHT, fruit=(4, 5)), (RIGHT,))
    assert after.snakes[0].body == ((1, 5), (2, 5), (3, 5), (4, 5))
    assert after.fruit != (4, 5)
    assert after.fruit not in after.snakes[0].body


def test_step_sortir_du_plateau_tue():
    after = step(solo(((X - 2, 5), (X - 1, 5)), RIGHT), (RIGHT,))
    assert not after.snakes[0].alive
    assert after.snakes[0].body == ((X - 2, 5), (X - 1, 5))  # il garde son corps


def test_step_se_mordre_tue():
    #   (1,4) (2,4)
    #   (1,5) (2,5) ← la tête, qui monte en (2,4)
    body = ((2, 4), (1, 4), (1, 5), (2, 5))
    after = step(solo(body, RIGHT), (UP,))
    assert not after.snakes[0].alive


def test_fruits_rejouables():
    # Même graine, mêmes coups : la même partie, fruits compris.
    a = new_game(3, players=1)
    b = new_game(3, players=1)
    for _ in range(5):
        a, b = step(a, (DOWN,)), step(b, (DOWN,))
    assert a == b


# --- étape 2 : pas de demi-tour --------------------------------------------------


def test_step_refuse_le_demi_tour():
    after = step(solo(((1, 5), (2, 5), (3, 5)), RIGHT), (LEFT,))
    assert after.snakes[0].alive
    assert after.snakes[0].body[-1] == (4, 5)
    assert after.snakes[0].direction == RIGHT


def test_deux_touches_dans_le_meme_tour():
    # Le bug de l'ouverture : ↑ puis ← avant le déplacement. Avec step, seul le
    # dernier coup compte, et il est jugé sur la direction du dernier déplacement.
    after = step(solo(((1, 5), (2, 5), (3, 5)), RIGHT), (LEFT,))
    assert after.snakes[0].alive


# --- étape 3 : deux serpents ----------------------------------------------------


def test_duel_les_deux_avancent():
    after = step(new_game(0), (RIGHT, LEFT))
    assert after.snakes[0].body[-1] == (5, 10)
    assert after.snakes[1].body[-1] == (14, 9)


def test_duel_entrer_dans_l_autre_tue():
    me = Snake(((1, 5), (2, 5)), RIGHT)
    other = Snake(((3, 4), (3, 5), (3, 6)), DOWN)
    after = step(State((me, other), (0, 0)), (RIGHT, DOWN))
    assert not after.snakes[0].alive
    assert after.snakes[1].alive
    assert winner(after) == 1


def test_duel_tete_contre_tete():
    me = Snake(((1, 5), (2, 5)), RIGHT)
    other = Snake(((5, 5), (4, 5)), LEFT)
    after = step(State((me, other), (0, 0)), (RIGHT, LEFT))  # les deux arrivent en (3, 5)
    assert not after.snakes[0].alive
    assert not after.snakes[1].alive
    assert winner(after) is None


def test_duel_les_coups_sont_simultanes():
    # Le serpent 1 quitte (3, 5) au moment où 0 y entre : mais step juge les
    # deux coups sur l'état de départ, où (3, 5) est occupée.
    me = Snake(((1, 5), (2, 5)), RIGHT)
    other = Snake(((3, 5), (3, 4)), UP)
    after = step(State((me, other), (0, 0)), (RIGHT, UP))
    assert not after.snakes[0].alive
