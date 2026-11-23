# T3 – Le cœur du Snake, et un bot qui cherche son chemin

En T1, votre Snake tenait dans un seul fichier, et `move` modifiait la liste du serpent sur place. Nous allons maintenant séparer les règles du jeu de son affichage, avec un cœur *pur* : une fonction `step(state, moves)` qui reçoit l'état de la partie et les coups joués, et renvoie le nouvel état, sans rien modifier. Ce cœur servira à trois choses : jouer au clavier, tester les règles sans ouvrir de fenêtre, et surtout faire jouer des *bots*.

Car le Snake se joue désormais à deux : deux serpents sur le même plateau, et un seul fruit. Votre bot reçoit l'état de la partie, et répond une direction. Il entre au **tournoi de bots** du cours, jusqu'à la finale en S9.

## Rendu

Ce TP se commence en séance et se termine chez vous, **en binôme**. Chacun des deux pousse le même dossier `T3/` dans son dépôt `python-homework`, avant le **lundi 7 décembre 2026, 23 h 59** (cf. <https://python.mines.prasquier.dev/rendre/>). Écrivez vos deux noms en tête de `bot.py`.

Ce qui est attendu : les étapes 0 à 8, des tests au vert (`uv run pytest`), et aucune remarque de `uv run ruff check .`. Le `bot.py` rendu est celui qui entre au tournoi : la première manche se joue en début de S4.

Vous avez cinq semaines : la fin de l'énoncé propose donc cinq bonus, de ★ à ★★★, qui rapportent chacun 1 point de plus sur la note du T3 (cf. « Les bonus »).

## Et l'IA ?

Même règle qu'en T1 et T2 : l'IA peut vous expliquer une erreur ou une notion (un parcours en largeur, par ex.), mais **on ne copie jamais son code**. On comprend sa réponse assez bien pour réécrire le code soi-même, fenêtre de l'IA fermée. Complétion automatique coupée. Au tournoi, comme aux checkoffs, chacun des deux doit pouvoir expliquer chaque ligne de son bot.

## Mode d'emploi

Le projet est découpé en plusieurs fichiers, chacun avec son rôle :

| Fichier | Son rôle | Importe pygame ? |
|---|---|---|
| `game.py` | les règles : `State`, `Snake`, `step`… | non |
| `bot.py` | **votre bot** : `move(state, me)` | non |
| `hasard.py`, `tout_droit.py` | deux adversaires, déjà écrits | non |
| `arena.py` | l'arène : fait jouer des bots, sans fenêtre | non |
| `render.py` | l'affichage : jouer au clavier, ou regarder une partie | **oui** |
| `tests/` | les tests de `game.py` et de `bot.py` | non |

Vous n'écrivez que dans `game.py` (la fonction `step`), dans `bot.py`, et dans `tests/test_bot.py` à la dernière étape (les bonus ajoutent quelques fichiers, cf. la fin de l'énoncé). Gardez les noms et les paramètres des fonctions : les tests et l'arène s'en servent. Un commit à chaque étape qui marche, comme d'habitude.

## Étape 0 – On s'installe, et on lit l'état

Dézippez `T3-bot.zip` à la racine de votre dépôt : vous obtenez un dossier `T3/`. Ouvrez-le dans VS Code (le dossier `T3` lui-même), puis :

```bash
uv run pytest
```

Le premier `uv run` installe pygame-ce et pytest, déclarés dans `pyproject.toml`. Trois tests passent déjà ; les autres tombent sur des `raise NotImplementedError("étape …")`.

Lisez le haut de `game.py` : les deux classes `Snake` et `State`, puis les fonctions déjà écrites. Ensuite, dans la console :

```bash
uv run python -i game.py
```

```python
>>> state = new_game(seed=1)
>>> state
>>> state.snakes[0].head()
>>> state == new_game(seed=1)
>>> state is new_game(seed=1)
>>> state.fruit = (0, 0)
>>> state.snakes[0].body.append((5, 10))
```

Devinez chaque réponse avant de taper. Pourquoi le corps du serpent est-il un tuple, et pas une liste comme en T1 ?

## Étape 1 – `step`, un serpent seul

Écrivez `step(state, moves)` pour une partie à un seul serpent : `moves` est alors un tuple d'une seule direction, `(UP,)` par ex. Le serpent :

- avance d'une case dans la direction choisie : la tête s'ajoute en fin de corps, la queue disparaît ;
- grandit s'il arrive sur le fruit (la queue reste), et un nouveau fruit tombe : `place_fruit(state.seed, state.turn + 1, cases_occupées)` ;
- meurt s'il sort du plateau ou arrive sur une case de son corps (la queue comprise, comme en T1). Il garde alors son corps, avec `alive=False`.

`step` renvoie un nouveau `State`, avec `turn` augmenté de 1. Il ne modifie rien : d'ailleurs, il ne le pourrait pas !

💡 Pour calculer le nouveau corps : `body[1:] + (head,)` quand il avance, `body + (head,)` quand il mange. `next_head` et `in_scope` sont déjà écrites.

Les tests de l'étape 1 passent ? Jouez :

```bash
uv run render.py vous --solo
```

## Étape 2 – Pas de demi-tour

Si la direction demandée est l'inverse de la direction actuelle (`is_reverse`), le serpent garde sa direction.

Rejouez, et tentez le bug de l'ouverture de séance : le serpent va vers la droite, tapez très vite ↑ puis ←. Que se passe-t-il, et pourquoi le bug a-t-il disparu ? Lisez la boucle de `render.py` pour répondre.

## Étape 3 – Deux serpents

`moves` contient maintenant une direction par serpent, et **tous les serpents avancent en même temps**. Calculez donc toutes les nouvelles têtes à partir de l'état de départ, avant de construire le moindre nouveau serpent. Un serpent meurt aussi :

- s'il arrive sur une case occupée par l'autre serpent (dans l'état de départ) ;
- si les deux têtes arrivent sur la même case : tête contre tête, les deux meurent.

Une partie s'arrête dès qu'un serpent meurt, ou au bout de 500 tours (le plus long gagne). Affrontez le bot `hasard` :

```bash
uv run render.py
```

## Étape 4 – Un bot qui ne meurt pas tout de suite

À partir d'ici, vous écrivez votre bot, dans `bot.py`. Pour l'instant, il va tout droit :

```bash
uv run arena.py bot                 # seul : combien de fruits ?
uv run arena.py bot hasard          # contre hasard.py, sur 20 parties × 2
uv run render.py bot hasard         # pour regarder
```

Écrivez `safe_moves(state, me)` : les directions qui ne tuent pas votre serpent au prochain tour, en supposant que l'autre continue tout droit. Pas besoin de réécrire les règles : **essayez** chaque coup avec `step`, et regardez si votre serpent est encore vivant dans l'état obtenu. C'est tout l'intérêt d'un `step` pur : le bot peut imaginer l'avenir sans toucher à la vraie partie.

Puis faites jouer à `move` la première direction de `safe_moves` (ou tout droit, si la liste est vide). Combien de tours votre bot tient-il maintenant ?

## Étape 5 – Le parcours en largeur

Pour aller chercher le fruit, il faut un chemin qui évite les corps. Le *parcours en largeur* (en anglais *breadth-first search*, BFS) trouve les plus courts chemins sur une grille : on part de la case de départ, on visite ses voisines (distance 1), puis leurs voisines (distance 2), et ainsi de suite, comme une tache d'encre qui s'étale.

On range les cases à visiter dans une *file* : on ajoute à la fin, on retire au début. En Python, c'est une `collections.deque` :

```python
queue = deque([start])
tile = queue.popleft()      # la plus ancienne
queue.append(other)         # à la fin
```

Écrivez `distances(state, start)`, qui renvoie un dictionnaire `{case: distance}` pour toutes les cases libres atteignables depuis `start` (et `start` lui-même, à distance 0). L'algorithme :

1. `dist = {start: 0}`, et une file qui contient `start` ;
2. tant que la file n'est pas vide : retirer la plus ancienne case, `tile` ;
3. pour chaque voisine libre de `tile` (`neighbours` est déjà écrite) qui n'est pas encore dans `dist` : sa distance est `dist[tile] + 1`, et on l'ajoute à la file.

Pourquoi est-ce bien la plus courte distance ? Parce que la file sort les cases dans l'ordre de leur distance : toutes celles à 1, puis toutes celles à 2… Une case reçoit sa distance la première fois qu'on la voit, c-à-d. par le plus court chemin.

## Étape 6 – Vers le fruit

Écrivez `first_step(state, start, goal)` : la première direction d'un plus court chemin de `start` à `goal`, ou `None` si `goal` est inatteignable. C'est le même parcours, mais au lieu de la distance, chaque case retient **la direction du premier pas** qui y mène : les voisines de `start` retiennent la direction qui y va, et les autres héritent de celle de la case d'où on les a vues.

Puis, dans `move` : la direction de `first_step` vers le fruit, si elle fait partie de `safe_moves` ; sinon, une direction sûre ; sinon, tout droit. Mesurez :

```bash
uv run arena.py bot
uv run arena.py bot hasard
```

Mon bot, écrit comme ci-dessus, mange environ 34 fruits par partie en solo.

## Étape 7 – Supposer le pire

Lancez `uv run arena.py bot hasard` : votre bot ne perd presque jamais, mais il fait beaucoup de matchs nuls. Regardez-en un (`uv run render.py bot hasard --graine 1`) : pouvez-vous deviner d'où viennent ces nuls ?

Le souci vient de `safe_moves`, qui suppose que l'autre va tout droit. Or `hasard` tourne souvent : il arrive alors sur la case où votre tête arrivait aussi, et c'est le tête-contre-tête, où les deux serpents meurent. Écrivez donc `sure_moves(state, me)` : les directions de `safe_moves` où votre serpent survit **quelle que soit** la réponse de l'autre. Concrètement, pour chaque direction `d` de `safe_moves`, essayez avec `step` les quatre directions de l'autre (un demi-tour est refusé par `step`, il revient à aller tout droit) ; `d` est sûre si votre serpent est vivant dans les quatre états obtenus. En solo, il n'y a personne d'autre : `sure_moves` renvoie simplement `safe_moves`.

Puis, dans `move`, cherchez la direction dans `sure_moves` d'abord ; si cette liste est vide, prenez `safe_moves` faute de mieux (vous pariez alors que l'autre va tout droit). Mesurez à nouveau :

```bash
uv run arena.py bot hasard
```

Mon bot passe ainsi de 7 à 32 victoires sur 40, avec 5 nuls au lieu de 33.

## Étape 8 – Vos tests

Dans `tests/test_bot.py`, ajoutez au moins deux tests à vous, sur une situation que vous avez vue mal tourner en regardant votre bot (`render.py`). Construisez l'état à la main, comme le font les tests déjà écrits.

## Le tournoi

Votre `bot.py` affronte ceux des autres binômes, en duel, sur des graines fixes : chaque paire joue chaque graine deux fois, en changeant de côté. Le bot de l'étape 7 est la référence à battre. Les règles du tournoi :

- votre bot ne doit importer ni pygame, ni rien d'autre qu'un module de la bibliothèque standard ;
- il a 0,1 s par coup ; au-delà, il va tout droit pour ce tour (l'arène vous prévient : « coups hors budget ») ;
- il ne doit jamais planter : une exception, et le match est perdu.

Pour faire mieux que la référence, les bonus ci-dessous sont autant de pistes : ne pas s'enfermer, prendre plus de place que l'autre, voir deux coups plus loin. Rien ne vous empêche d'en essayer d'autres !

## Coups de pouce

À ne lire qu'après plusieurs minutes bloqués.

- **`TypeError: can only concatenate tuple (not "list") to tuple`** : le corps est un tuple ; `body + (head,)` et pas `body + [head]`. Notez la virgule : `(head,)` est un tuple d'un élément, `(head)` n'est que `head` entre parenthèses.
- **`AttributeError: 'tuple' object has no attribute 'append'`** : c'est voulu, un tuple ne se modifie pas. Construisez un nouveau corps.
- **Étape 3, le test `les_coups_sont_simultanes` échoue** : vous avez sans doute construit le premier serpent avant de regarder où va le second. Calculez d'abord toutes les têtes et les cases occupées, sur l'état de départ.
- **Étape 7, `sure_moves` est toujours vide** : vous testez sans doute la survie de l'autre serpent, au lieu de la vôtre ; c'est `step(...).snakes[me].alive` qu'il faut regarder.
- **Le bot tourne en rond sans manger** : vérifiez que `first_step` renvoie la direction du *premier* pas, et pas celle du dernier.
- **`uv run arena.py bot` est très lent** : votre `distances` revisite des cases déjà vues. Le test `nxt not in dist` doit venir avant l'ajout à la file.

## Les bonus

Chaque bonus réussi rapporte 1 point de plus sur la note du T3, soit 5 points au plus. Un bonus compte s'il remplit trois conditions : son critère est atteint quand je relance la commande indiquée, ses tests passent, et chacun des deux sait l'expliquer (aux checkoffs, ou au tournoi). Ils sont indépendants : faites-les dans l'ordre que vous voulez, mais finissez d'abord les étapes 0 à 8. Listez ceux que vous avez faits en tête de `bot.py`, sous vos noms (`Bonus : 1, 4`, par ex.).

Avant de commencer, gardez une copie de votre bot de l'étape 7 : elle servira d'adversaire, et je m'en servirai pour vérifier vos critères.

```bash
cp bot.py etape7.py
```

Les temps indiqués sont ceux que j'estime pour un binôme qui a fini l'étape 8. Comme pour les étapes, l'IA peut expliquer une idée, mais on ne copie jamais son code.

### Bonus 1 ★ – Pas de cul-de-sac (1 h 30)

En solo, votre bot meurt de temps en temps : il fonce vers le fruit et s'enferme dans une poche de son propre corps. Écrivez `room(state, me, d)`, le nombre de cases que votre tête peut atteindre après le coup `d` (jouez-le avec `step`, puis `len(distances(...))` sur l'état obtenu), et 0 si ce coup vous tue. Puis, dans `move` : si le coup vers le fruit laisse moins de cases que la longueur de votre serpent, jouez plutôt le coup sûr qui laisse le plus de place.

💡 Pour trouver ce coup, une boucle suffit : on garde le meilleur vu jusqu'ici, comme on chercherait un maximum à la main.

Critère : `uv run arena.py bot -n 100` affiche `0 morts` (mon bot de l'étape 7 en a 11). Ajoutez un test : un couloir fermé, où le fruit est au fond, et où `move` refuse d'y entrer.

### Bonus 2 ★ – Pourquoi meurt-on ? (1 h 30)

Pour améliorer un bot, il faut savoir comment il perd. Écrivez un fichier `stats.py`, qui contient une fonction pure `cause(before, after, i)` : elle reçoit l'état avant et l'état après un tour, et renvoie pourquoi le serpent `i` est mort pendant ce tour (`"mur"`, `"lui-même"`, `"l'autre"` ou `"tête-contre-tête"`), ou `None` s'il est toujours vivant. Le reste du fichier rejoue des parties, en important `arena` et `game`, et compte les causes :

```bash
uv run stats.py bot hasard
```

```text
bot    : 1 mur, 0 lui-même, 2 l'autre, 4 tête-contre-tête (sur 40 parties)
hasard : 3 mur, 9 lui-même, 21 l'autre, 4 tête-contre-tête
```

(les nombres ci-dessus sont inventés). Critère : la commande affiche ce bilan, et `tests/test_stats.py` teste `cause` sur au moins trois états construits à la main, un par cause.

💡 `arena.play` ne renvoie que l'état final : pour voir chaque tour, refaites la boucle de `play` dans `stats.py`, sans recopier les règles (c'est `step` qui joue).

### Bonus 3 ★★ – Votre propre tournoi (2 h)

Écrivez un second bot, `rival.py`, avec une autre stratégie que celle de `bot.py` (il suit les murs, il chasse la tête de l'autre, il ne mange que les fruits de son côté du plateau…). Puis `tournoi.py`, qui fait jouer tous contre tous les bots donnés, avec `arena.play`, et affiche le classement : 3 points par victoire, 1 par nul.

```bash
uv run tournoi.py bot etape7 rival hasard tout_droit
```

Critère : `uv run arena.py rival hasard` donne plus de victoires à `rival` que de défaites, et le classement s'affiche, trié du premier au dernier.

💡 Pour trier sans rien de nouveau : `sorted` sait trier une liste de tuples `(points, nom)`, en comparant d'abord les points ; `reverse=True` met le premier en tête.

### Bonus 4 ★★ – Prendre de la place (2 h 30)

En duel, le fruit n'est pas tout : celui qui contrôle le plus de cases finit par enfermer l'autre. Une case est *à vous* si votre tête y arrive strictement avant celle de l'autre : deux appels à `distances`, un depuis chaque tête, suffisent à les compter. Écrivez `territory(state, me)`, puis, dans `move`, quand le fruit n'est pas pour vous (l'autre en est plus près, ou le coup vous enferme), jouez le coup sûr qui vous laisse le plus de territoire, contre la pire réponse de l'autre (comme à l'étape 7, essayez ses quatre directions avec `step`).

Critère : `uv run arena.py bot etape7` donne au moins 26 victoires sur 40, et `uv run arena.py bot hasard` au moins 30. Ajoutez un test de `territory` sur un petit état construit à la main. Puis gardez une copie : `cp bot.py territoire.py`.

### Bonus 5 ★★★ – Deux coups d'avance (4 h et plus)

Au bonus 4, votre bot regarde un coup devant lui. Regardons-en deux : pour chacun de vos coups, l'autre répond au pire pour vous ; puis vous rejouez votre meilleur coup ; puis l'autre répond encore au pire ; et c'est seulement alors qu'on compte votre territoire. C'est l'idée du *minimax*, que vous écrirez à la main, avec des boucles imbriquées (ou une fonction qui s'appelle elle-même, si vous êtes à l'aise).

⚠️ Cela fait beaucoup de parcours en largeur par coup, et le budget est de 0,1 s : mesurez-le avec `time.perf_counter()`, comme l'arène, et cherchez ce qui coûte. Un indice : regardez combien de fois `neighbours` recalcule l'ensemble des obstacles pendant un seul appel à `distances`.

Critère : `uv run arena.py bot territoire` donne plus de victoires que de défaites, et l'arène n'affiche aucun coup hors budget, ni contre `territoire`, ni contre `hasard`.

Pour toute question, posez-la depuis votre lien personnel (« Poser une question »), ou en début de séance.
