# T5 – Deux interrupteurs, une lampe

En T4, vous avez réglé les poids de vos bots à la main. Cette fois, nous allons demander à Python de trouver les réglages.

La lampe doit s’allumer quand **un seul** des deux interrupteurs est levé. Si vous levez le second, elle doit donc s’éteindre ! C’est le « ou exclusif », que nous abrégerons en **XOR**.

## Rendu

Déposez `T5/reseau.py` dans `python-homework` au plus tard le **4 janvier 2027 à 23 h 59**. Gardez vos annotations et vos vérifications.

Répondez aux quatre questions numérotées en commentaire dans `reseau.py`. À chaque question, copiez le modèle à l’endroit indiqué, gardez son numéro et remplacez les `...` par votre réponse. Les autres questions vous guident dans vos essais.

## Et l'IA ?

Comme en T4, vous pouvez demander à l’IA de vous expliquer une erreur ou une notion. Coupez la complétion automatique. Fermez la fenêtre de l’IA avant d’écrire votre code vous-même. Vous devez pouvoir expliquer chaque ligne.

## Mode d'emploi

Reprenez là où vous en êtes. Gardez vos `assert` au fur et à mesure. Si l’un d’eux échoue, Python s’arrête à la ligne correspondante. Au besoin, consultez les « Coups de pouce » à la fin du sujet.

## Étape 0 – On s'installe

Rouvrez le fichier `T5/reseau.py` commencé en séance. Dans VS Code, ouvrez un terminal dans le dossier `T5/` pour lancer les commandes ci-dessous.

Si vous avez manqué la séance, dézippez `T5-micrograd.zip` à la racine de `python-homework`, puis créez `reseau.py` dans le dossier `T5/`.

Si votre dossier `T5/` ne contient pas encore de fichier `pyproject.toml`, lancez une fois `uv init --bare` dans ce dossier.

Tout au long du TP, lancez votre programme avec **`uv run reseau.py`**. Jusqu’à l’étape 3 incluse, nous écrirons du Python pur. Ensuite, nous utiliserons uniquement `Value` de `micrograd` pour la dérivation. N’utilisez ni NumPy, ni PyTorch, ni autre bibliothèque de calcul.

## Étape 1 – Fabriquer une fonction de score · 5 min

Comme en T4, nous allons distinguer deux appels. Avec `score = fabrique(2, -1, -1)`, nous choisissons les réglages une fois pour toutes. Avec `score(1, 0)`, nous essayons une position des interrupteurs. Nous pouvons ensuite essayer `score(1, 1)` sans redonner les réglages.

Écrivez `fabrique(a, b, c)`. Elle renvoie une fonction qui reçoit `x` et `y` et calcule le **score affine** `a * x + b * y + c`. Gardez le score brut, même négatif. Nous ajouterons les annotations de type à l’étape 3.

Pour vérifier vos appels, ajoutez ces lignes après votre définition.

```python
score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2
```

Lancez `uv run reseau.py`. Si le programme se termine sans rien afficher, les trois vérifications sont passées.

## Étape 2 – Un seul score suffit-il ? · 10 min

`x` décrit l'interrupteur de gauche et `y` celui de droite. Chaque interrupteur a deux positions, 0 pour baissé et 1 pour levé. Le couple `(0, 1)` signifie donc que seul l'interrupteur de droite est levé.

| Couple (x, y) | Lampe ET | Lampe XOR |
|---|---:|---:|
| (0, 0) | 0 | 0 |
| (0, 1) | 0 | 1 |
| (1, 0) | 0 | 1 |
| (1, 1) | 1 | 0 |

Pour le ET, il faut lever les deux interrupteurs. Pour le XOR, il faut en lever exactement un. Dans les deux cas, nous allumons la lampe si le score est **strictement positif**. Ainsi, avec les trois tests de l’étape 1, les scores 1, 0 et −2 donnent respectivement les décisions 1, 0 et 0.

1. Écrivez `table(score)`. Appelez `score(x, y)` pour chacun des quatre couples du tableau. Renvoyez la liste des quatre décisions dans cet ordre. Affichez-la pour vérifier que vous obtenez des entiers `0` ou `1`. Attention, `False == 0` et `True == 1` en Python. Le test suivant peut donc réussir avec des booléens !
2. Dans votre fichier, affectez aux variables `a`, `b` et `c` trois nombres de votre choix pour obtenir le ET. Vérifiez votre choix avec `assert table(fabrique(a, b, c)) == [0, 0, 0, 1]`.

**Q1.** Pouvez-vous obtenir `[0, 1, 1, 0]` en changeant seulement les trois coefficients ? Justifiez votre réponse pour **tous les coefficients réels**. Quelques essais ne suffisent pas.

Complétez ce commentaire juste après votre test du ET.

```python
# Q1 – XOR avec un seul score affine et un seuil (étape 2)
# Possible ou impossible ? ...
# Justification valable pour tous les coefficients réels ...
```

## Étape 3 – De la fonction à l’objet · 15 min

Bientôt, nous voudrons modifier les réglages après chaque essai. Rangeons-les dans les attributs d’un objet. Comment garder l’appel `score(x, y)` dans `table` ?

### Pourquoi écrire `__call__` ?

Quand vous écrivez `len(serpent)`, Python fait appel à la méthode `__len__`. Pour les parenthèses, la méthode s’appelle `__call__`. Voici un exemple à essayer dans la console Python.

```python
class Double:
    def __call__(self, x):
        return 2 * x

double = Double()
assert double(3) == 6
```

`Double()` crée l’objet. Quand vous écrivez ensuite `double(3)`, Python appelle sa méthode `__call__` avec 3 pour valeur de `x`.

### Remplacer la fonction par un neurone

Dans `reseau.py`, écrivez une classe `Neurone`. Son constructeur `__init__` conserve les deux poids `a` et `b` et le biais `c` dans `self.a`, `self.b` et `self.c`. Sa méthode `__call__` reçoit `x` et `y` et calcule le même score brut qu’à l’étape 1.

Reprenez vos trois coefficients du ET et ajoutez ces tests **sans modifier la fonction** `table`.

```python
et = Neurone(a, b, c)
assert table(et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4) == fabrique(2, -1, 1)(3, 4)
```

### Que peut-on passer à `table` ?

Dans `table`, vous appelez `score(x, y)`. Une fonction et un neurone peuvent tous deux convenir. Donnons un nom à ce contrat, après les imports.

```python
from collections.abc import Callable

Score = Callable[[float, float], float]
```

Annotez `fabrique` (trois `float` en entrée, un `Score` en sortie), la fonction qu'elle renvoie et `Neurone.__call__` (deux `float` en entrée, un `float` en sortie). Laissez `self` sans annotation. Annotez aussi `table`, qui reçoit un `Score` et renvoie une `list[int]`.

Pour `Neurone.__init__`, annotez les trois coefficients avec `float` et le retour avec `None`.

Si vous avez essayé `table(fabrique)` en séance, retirez cette ligne. `table` attend une fonction qui reçoit deux nombres. C’est la fonction que vous obtenez en écrivant `fabrique(a, b, c)`.

Lancez `uvx mypy reseau.py`, puis `uv run reseau.py`. Les deux commandes doivent réussir avant de poursuivre. Gardez vos annotations. Le contrôle avec mypy s’arrête ici.

## Étape 4 – Mesurer l’effet de chaque coefficient · 15 min

À l’étape 2, vous avez cherché à la main des coefficients pour le ET. Pour le XOR, un seul neurone ne suffit pas. Nous allons en relier trois et demander à Python de trouver les coefficients qui rapprochent le plus possible les quatre prédictions de `[0, 1, 1, 0]`. C’est ce que nous appellerons *apprendre*.

Commençons avec un seul neurone. Avant de changer un nombre, encore faut-il savoir quel effet il a sur le résultat !

### 4.1 – Que peut-on régler ?

Reprenons le test de l’étape 3. Dans `n = Neurone(2, -1, 1)`, les trois nombres sont les *paramètres* du neurone. Le poids `a` multiplie la première entrée, le poids `b` multiplie la seconde et le biais `c` s’ajoute à la somme.

Dans `n(3, 4)`, les nombres 3 et 4 sont les **entrées** du test. Gardons-les fixes pour faire nos calculs. Le score vaut donc `a * 3 + b * 4 + c`, soit `2 * 3 - 4 + 1 = 3`. Nous reviendrons aux interrupteurs à l’étape 5.

![Pour chaque essai, nous repartons de la première ligne et nous augmentons un seul poids de 1.](reglages.svg)

Pourquoi le score augmente-t-il de 3 quand `a` passe de 2 à 3 ? Nous avions deux fois 3 et nous avons maintenant trois fois 3. De même, quand `b` passe de −1 à 0, nous cessons de retrancher 4.

### 4.2 – Comment micrograd calcule-t-il l’effet du premier poids ?

Laissons `b` et `c` à leurs valeurs de départ. Nous pouvons regrouper `-4 + 1` en `-3`. Il reste à multiplier le premier poids par 3, puis à retrancher 3.

Ajoutez cette ligne en tête de `reseau.py` et lancez `uv run reseau.py`.

```python
from micrograd.engine import Value
```

Vous obtenez `ModuleNotFoundError: No module named 'micrograd'` ? Rappelez-vous comment vous avez ajouté `pygame-ce` au projet du T1. Retrouvez la commande `uv` qui ajoute cette fois `micrograd` au projet `T5`. Vérifiez que son nom apparaît dans les `dependencies` de `pyproject.toml`, puis relancez le programme.

Une fois l’import réussi, essayez ce bout de code à la fin du fichier.

```python
poids = Value(2)
produit = poids * 3
essai = produit - 3
print(poids.data, produit.data, essai.data)
```

Vous lisez `2 6 3`. Chaque opération a créé une nouvelle `Value`. Elle contient le résultat dans `.data` et garde en mémoire l’opération et les valeurs qui ont servi à le calculer. Ainsi, à partir de `essai`, micrograd peut retrouver `produit`, puis `poids`.

> Le [dépôt de micrograd](https://github.com/karpathy/micrograd) est tout petit. Profitez-en pour lire le code source ! Ouvrez [le constructeur de `Value`](https://github.com/karpathy/micrograd/blob/7bc720e951fe422b8f8814aa5aa1b64121d26b4c/micrograd/engine.py#L5-L11). Repérez où sont rangés le nombre (`data`) et les valeurs utilisées pour le calcul (`_prev`). À combien `grad` est-il initialisé ?

Avant de lancer la suite, essayez de prévoir le dernier affichage. Quel nombre nous indiquera de combien le score augmente quand le poids passe de 2 à 3 ?

```python
print(poids.grad, produit.grad, essai.grad)
essai.backward()
print(poids.grad, produit.grad, essai.grad)
```

Vous devez lire `0 0 0` avant l’appel à `backward()`, puis `3 1 1`. Lisez le calcul de gauche à droite, puis le retour de droite à gauche.

```text
              poids          produit          essai
Calcul          2    ── × 3 ──►  6    ── − 3 ──►  3
Retour          3    ◄─────────  1    ◄─────────  1
```

- Micrograd commence par fixer `essai.grad` à 1. Il va mesurer comment chaque nombre du calcul influe sur `essai`.
- Soustraire une constante conserve les écarts. Si `produit` augmente de 1, `essai` augmente aussi de 1.
- En revanche, multiplier par 3 triple les écarts. Si `poids` augmente de 1, `essai` augmente de 3.

Vérifiez avec `print(poids.data, poids.grad)`. Vous devez lire `2 3`. **Le poids vaut toujours 2.** `backward()` a calculé son influence sur le résultat et l’a écrite dans `.grad`.

> Lisez [les trois dernières lignes de `backward()`](https://github.com/karpathy/micrograd/blob/7bc720e951fe422b8f8814aa5aa1b64121d26b4c/micrograd/engine.py#L68-L70). Retrouvez le 1 de droite et le mot Python qui fait parcourir les opérations en sens inverse.

### 4.3 – Retrouver les scores de l’étape 3

Retirez les lignes de l’essai, de `poids = Value(2)` jusqu’au dernier affichage. Gardez l’import de `Value`. Modifiez maintenant la classe `Neurone` que vous avez déjà écrite.

1. Dans `__init__`, faites de chacun des trois paramètres une `Value`. Inspirez-vous de la façon dont vous avez créé `poids`.
2. Gardez la formule de `__call__`. Son résultat est désormais une `Value`. Adaptez son annotation de retour.
3. Adaptez vos deux tests de l’étape 3. Pour comparer le résultat de `n(3, 4)` au nombre renvoyé par `fabrique`, quel attribut de la `Value` faut-il lire ?

Pour le test du ET, laissez `table` telle quelle. Écrivez une petite fonction `score_et(x, y)` qui appelle `et` et renvoie le nombre contenu dans sa réponse. Vérifiez que `table(score_et)` donne toujours `[0, 0, 0, 1]` et que le score de `n(3, 4)` vaut toujours 3.

### 4.4 – Que vaut le gradient ?

Dans le petit essai, nous suivions un seul poids. Dans le neurone, chacun des trois paramètres est une `Value`. Un seul appel à `backward()` suffit pour mesurer leurs trois effets.

Ajoutez à `Neurone` une méthode `parametres(self)` qui renvoie les trois objets dans une liste, dans l’ordre `a`, `b`, `c`. En fin de fichier, calculez le score de `n(3, 4)`, appelez `backward()` sur ce score, puis parcourez `n.parametres()` pour afficher `.data` et `.grad` pour chacun.

| Paramètre | Valeur de départ (`.data`) | Effet sur le score (`.grad`) |
|---|---:|---:|
| `a` | 2 | 3 |
| `b` | −1 | 4 |
| `c` | 1 | 1 |

Les trois nombres de la dernière colonne forment le *gradient* du score. Vous reconnaissez les deux augmentations du dessin.

Avant de relancer, prévoyez ce qui changera si vous remplacez `n(3, 4)` par `n(4, 3)` **uniquement dans cet essai**. Vérifiez votre prédiction, puis rétablissez l’ordre initial.

**Q2.** Si vous augmentez seulement le biais `c` de 1, de combien le score augmente-t-il ? En vous appuyant sur la formule du score, expliquez pourquoi `n.c.grad` vaut 1 quelles que soient les entrées.

Complétez ce commentaire juste après l’affichage des gradients.

```python
# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score ...
# Pourquoi cette variation ne dépend-elle ni de x ni de y ? ...
```

## Étape 5 – Brancher trois neurones · 25 min

### 5.1 – Suivre un exemple à la main

Revenons aux interrupteurs. Pour le XOR, nous voulons reconnaître deux situations. Le neurone `gauche` va détecter que seul l’interrupteur de gauche est levé. Le neurone `droite` fera de même pour celui de droite. Le troisième, `sortie`, recevra leurs deux réponses.

Voici les réglages de départ. Comme chaque neurone possède deux poids et un biais, nous avons neuf paramètres à ajuster.

| Neurone | Poids `a` | Poids `b` | Biais `c` |
|---|---:|---:|---:|
| `gauche` | `0.6` | `-0.6` | `-0.1` |
| `droite` | `-0.6` | `0.6` | `-0.1` |
| `sortie` | `0.5` | `0.5` | `0.1` |

Levons l’interrupteur de gauche. Avec `(1, 0)`, le score de `gauche` vaut `0.6 * 1 - 0.6 * 0 - 0.1`, soit 0,5. Celui de `droite` vaut −0,7. Si nous additionnions ces deux scores, le second effacerait complètement le signal du premier !

Pour éviter cela, chaque détecteur garde la partie positive de son score. Cette opération s’appelle *ReLU*. Elle ramène −0,7 à zéro et conserve 0,5 tel quel.

> Regardez [la première ligne de calcul de `relu()`](https://github.com/karpathy/micrograd/blob/7bc720e951fe422b8f8814aa5aa1b64121d26b4c/micrograd/engine.py#L45-L46). Pour chacun des deux scores, quelle branche du `if` Python choisit-il ?

```text
          ┌─ gauche ──  0,5 ── ReLU ── 0,5 ─┐
(1, 0) ───┤                                 ├─ sortie ── 0,35
          └─ droite ── −0,7 ── ReLU ── 0   ─┘
```

Le dernier neurone reçoit donc 0,5 et 0. Il calcule `0.5 * 0.5 + 0.5 * 0 + 0.1`, soit 0,35. Nous visons 1. Il reste du travail !

**Q3.** Cette fois, seul l’interrupteur de droite est levé. Prenez donc `x = 0` et `y = 1`. Gardez les mêmes poids et les mêmes biais.

Dans le dessin précédent, le dernier neurone recevait 0,5 en haut et 0 en bas. Que reçoit-il maintenant ? Refaites le calcul à la main en suivant les deux chemins.

```text
          ┌─ gauche ── ? ── ReLU ── ? ─┐
(0, 1) ───┤                            ├─ sortie
          └─ droite ── ? ── ReLU ── ? ─┘
```

Pour chaque chemin, écrivez le calcul avec les valeurs numériques, le score obtenu, puis la valeur après la ReLU. Arrêtez-vous à l’entrée du neurone `sortie`.

Placez ce commentaire juste au-dessus de la fonction `reseau` que vous allez écrire.

```python
# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = ... = ... | après ReLU = ...
# Droite | score = ... = ... | après ReLU = ...
```

### 5.2 – Refaire le trajet en Python

Avec les coefficients du tableau, créez les trois objets `gauche`, `droite` et `sortie` **une seule fois**, en dehors de toute fonction. Si vous les recréiez à chaque appel, que deviendraient les réglages appris ?

Écrivez `reseau(x, y)` en suivant le dessin. Les deux détecteurs reçoivent les mêmes entrées. Appelez `.relu()` sur chacun de leurs scores, puis donnez les deux réponses à `sortie`, dans l’ordre gauche, droite. Renvoyez le score brut de ce dernier neurone.

La méthode `.relu()` renvoie une nouvelle `Value`. Gardez cet objet pour conserver la trace du calcul. Les entrées d’un neurone peuvent donc être des nombres ou des `Value`. Adaptez le type de `x` et de `y` dans `Neurone.__call__` en utilisant `float | Value`.

### 5.3 – Vérifier les quatre prédictions

| Entrées | Prédiction de départ | Cible XOR |
|---|---:|---:|
| (0, 0) | 0,10 | 0 |
| (0, 1) | 0,35 | 1 |
| (1, 0) | 0,35 | 1 |
| (1, 1) | 0,10 | 0 |

Ajoutez `from math import isclose` en tête du fichier pour comparer les nombres malgré les arrondis. Écrivez un test par ligne, sur le modèle de `assert isclose(reseau(1, 0).data, 0.35)`. Si l’un des tests échoue, affichez le nombre à la sortie de chaque ReLU pour repérer où votre calcul s’écarte du dessin.

## Étape 6 – Faire apprendre le réseau · 35 min

### 6.1 – Comment savoir si le réseau progresse ?

Que se passerait-il si nous augmentions le biais de `sortie` ? Les quatre prédictions augmenteraient. Nous nous rapprocherions de 1 sur les deux lignes du milieu, mais nous nous éloignerions de 0 sur les deux autres.

Pour juger l’ensemble, calculons la *perte*. Comme pour le bouton de la séance, nous prenons le carré de chaque écart à la cible. Ainsi les écarts de signes opposés ne s’annulent pas.

Pour `(1, 0)`, la prédiction vaut 0,35 et nous visons 1. L’écart vaut donc −0,65. Cette ligne contribue pour 0,4225 à la perte. Faites le même calcul pour les trois autres lignes. En additionnant les quatre carrés, vous devez obtenir 0,865. Une prédiction parfaite sur les quatre lignes donnerait zéro.

À partir du tableau de l’étape 5, construisez une liste `exemples` de quatre triplets `(x, y, cible)`. Pour `(1, 0)`, le triplet est donc `(1, 0, 1)`. Les cibles resteront fixes pendant l’apprentissage.

Écrivez `perte()`. Elle parcourt les quatre exemples, demande au réseau une nouvelle prédiction pour chacun et renvoie la somme des carrés des écarts. Vérifiez votre résultat avec `assert isclose(perte().data, 0.865)`.

Gardez les `Value` jusqu’au `return`. Si vous prenez `.data` dans la boucle, le test peut réussir alors que micrograd a perdu le chemin qui mène aux paramètres.

### 6.2 – Faut-il augmenter le biais de sortie ?

À l’étape 4, vous avez appelé `backward()` sur le score. Cette fois, la quantité que nous voulons faire baisser est la **perte sur les quatre exemples**. Adaptez votre essai de l’étape 4.4 pour mesurer l’effet du biais `sortie.c` sur cette perte. Affichez sa valeur et son gradient.

Vous devriez lire environ `0.1 -2.2`. Le biais vaut toujours 0,1. Le signe négatif indique qu’en l’augmentant un peu, nous ferons baisser la perte.

Vérifions sur le papier. Si le biais passe à 0,11, les prédictions passent de 0,10 à 0,11 et de 0,35 à 0,36. La nouvelle perte vaut `2 * 0.11 ** 2 + 2 * 0.64 ** 2`, soit 0,8434. Elle a donc baissé de 0,0216. Pour cette petite hausse de 0,01 du biais, le gradient prévoyait une variation de `-2.2 * 0.01`, soit −0,022. Cette fois, il donne une approximation, car la perte contient des carrés.

De combien le modifier ? Choisissons un *pas* de 0,05. Comme en séance, nous soustrayons le gradient multiplié par le pas. Faisons le premier calcul **sur le papier**.

```text
nouveau biais = 0,10 − 0,05 × (−2,2)
              = 0,10 + 0,11
              = 0,21
```

Avec un gradient positif, le même calcul diminuerait le paramètre. Nous pouvons donc utiliser la même ligne de Python pour les neuf paramètres.

### 6.3 – Programmer un tour

Écrivez `entraine(tours, pas)`. Rassemblez d’abord dans une liste `parametres` les trois paramètres de `gauche`, les trois de `droite` et les trois de `sortie`. Servez-vous de la méthode `parametres()` de l’étape 4. Vérifiez `assert len(parametres) == 9`.

Dans cette fonction, répétez les opérations suivantes `tours` fois.

1. Remettez à zéro le champ `.grad` de chaque paramètre. Sinon micrograd ajouterait le nouveau gradient à celui de l’essai précédent.
2. Recalculez la perte et son gradient une seule fois pour l’ensemble du réseau.
3. Parcourez à nouveau les neuf paramètres. Pour chacun, modifiez sa valeur `.data` en traduisant le calcul du biais en Python. Utilisez le pas reçu par la fonction et le gradient propre à ce paramètre.

> Comparez votre première boucle avec [la méthode `zero_grad()` de micrograd](https://github.com/karpathy/micrograd/blob/7bc720e951fe422b8f8814aa5aa1b64121d26b4c/micrograd/nn.py#L6-L8). Vous venez d’écrire la même chose pour vos trois neurones.

### 6.4 – Vérifier un tour, puis cent

À la fin du fichier, appelez trois fois votre fonction sans recréer les neurones entre les appels. Après chaque appel, vérifiez le résultat indiqué.

| Nombre de tours | Pas | Vérification |
|---:|---:|---|
| 100 | 0 | Recalculez et affichez la perte. |
| 1 | `0.05` | Retrouvez le calcul sur papier avec `assert isclose(sortie.c.data, 0.21)`. |
| 99 | `0.05` | Recalculez et affichez la perte. Elle doit être inférieure à 0,001. |

Le tour que vous venez de vérifier et les 99 suivants font bien 100 tours au pas de 0,05.

**Q4.** Reportez les deux pertes affichées en face des pas correspondants. Appuyez-vous sur la ligne qui modifie les paramètres pour expliquer l’effet du pas nul.

Complétez ce commentaire juste après la vérification de la perte finale.

```python
# Q4 – Pertes après 100 tours (étape 6.4)
# Pas de 0    | perte = ...
# Pas de 0,05 | perte = ...
# Effet du pas nul sur les paramètres et la perte ...
```

Et la lampe ? Affichez les quatre nouvelles prédictions. Une valeur de 0,002 est bien plus proche de 0 que de 1, pourtant le seuil de `table` allumerait la lampe. Choisissez donc 1 si la prédiction dépasse 0,5 et 0 sinon. Retrouvez-vous `[0, 1, 1, 0]` ?

## Coups de pouce

À ne lire qu’après quelques minutes de recherche.

- **Étape 1.** Si `score(1, 0)` échoue parce que `score` vaut `None`, regardez les deux `return`. La fonction intérieure renvoie un nombre. Que doit renvoyer `fabrique` ?
- **Étape 2.** Pour le XOR, dessinez un carré avec une case par couple. Additionnez les scores de (0, 0) et (1, 1), puis ceux de (0, 1) et (1, 0). Quels signes faudrait-il obtenir ?
- **Étape 3.** Si Python vous dit que le neurone n’est pas appelable, vérifiez les deux traits de soulignement de chaque côté de `call` et l’indentation de la méthode. Elle se trouve au même niveau que `__init__`.
- **Étape 4.** Si `backward()` manque, avez-vous pris `.data` trop tôt ? Gardez la `Value` dans une variable et ne lisez son nombre que pour l’affichage ou la comparaison.
- **Étape 5.** Si le score négatif de `droite` arrive jusqu’à `sortie`, vérifiez que vous avez bien gardé la nouvelle valeur renvoyée par `.relu()`.
- **Étape 6.** Pour la perte, vous pouvez partir de `Value(0)` et ajouter chaque carré (`ecart ** 2` en Python). Si vous obtenez trois listes au lieu de neuf paramètres, rappelez-vous que `liste1 + liste2` réunit leurs éléments. Si le biais est correct au premier tour mais que la perte augmente ensuite, regardez où vous remettez les gradients à zéro. Si les prédictions restent identiques, vérifiez que `reseau` utilise bien les trois mêmes objets d’un appel à l’autre.

## Pour aller plus loin

[Andrej Karpathy construit micrograd pas à pas](https://www.youtube.com/watch?v=VMj-3S1tku0) (vidéo en anglais).
