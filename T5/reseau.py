from micrograd.engine import Value
from collections.abc import Callable
from math import isclose

Score = Callable[[float, float], float]

def fabrique(a : float,b : float,c : float) -> Score :
    def score(x : float,y : float) -> float :
        return a * x + b * y + c
    return score


score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2


def table(score : Score) -> list[int]:
    t=[(0,0),(0,1),(1,0),(1,1)]
    res=[]
    for (x,y) in t:
         res.append(1 if score(x,y)> 0.5 else 0)
    return res

a,b,c = 1,1,-1
assert table(fabrique(a, b, c)) == [0, 0, 0, 1]


# Q1 – XOR avec un seul score affine et un seuil (étape 2)
# Possible ou impossible ? Impossible
# Justification valable pour tous les coefficients réels ...
# Supposons qu'il existe des réels a, b, c tels que la lampe soit allumée
# (score > 0) exactement pour (0,1) et (1,0), et éteinte (score <= 0) pour
# (0,0) et (1,1). Cela donne quatre conditions :
#   (0,0) : c <= 0
#   (1,1) : a + b + c <= 0
#   (0,1) : b + c > 0
#   (1,0) : a + c > 0
# En additionnant les deux dernières : a + b + 2c > 0.
# En additionnant les deux premières : a + b + 2c <= 0.
# On obtient a + b + 2c > 0 et a + b + 2c <= 0 : contradiction.
# Aucun triplet (a, b, c) de réels ne convient, donc le XOR ne peut pas être
# obtenu en changeant seulement les trois coefficients.



class Neurone:
    def __init__(self, a : float, b : float, c : float) -> None:
        self.a = Value(a)
        self.b = Value(b)
        self.c = Value(c)

    def __call__(self, x : float | Value , y : float | Value) -> Value:
        return self.a * x + self.b * y + self.c
    
    def parametres(self):
        return [self.a, self.b, self.c]

def score_et(x,y):
    return et(x,y).data


a,b,c = 1, 1, -1
et = Neurone(a, b, c)
assert table(score_et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
#assert n(3, 4) == fabrique(2, -1, 1)(3, 4)
#assert n(3, 4).data == 3



#poids = Value(2)
#produit = poids * 3
#essai = produit - 3
#print(poids.data, produit.data, essai.data)

#print(poids.grad, produit.grad, essai.grad)
#essai.backward()
#print(poids.grad, produit.grad, essai.grad)

#print(poids.data, poids.grad)
#res=n(3,4).data
#print(res) #on obtient 3
#n(3,4).backward()

#for x in n.parametres():
#    print(x,x.data,x.grad)

#on obtient Value(data=2, grad=3) 2 3
#           Value(data=-1, grad=4) -1 4
#           Value(data=1, grad=1) 1 1

# pour n(4,3) on obtient Value(data=2, grad=4) 2 4
#                        Value(data=-1, grad=3) -1 3
#                        Value(data=1, grad=1) 1 1

#on retrouve donc le fait que a.grad est égal à x et b.grad à y d'après la définition du score

n = Neurone(2, -1, 2)
res=n(3,4).data
#print(res) #on obtient  un score de 4

# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score augmente de 1 d'après la formule s=a*x+b*y+c. 
# Pourquoi cette variation ne dépend-elle ni de x ni de y ? Les deux premiers termes du score ne dépendent pas de c, donc l'écart est de 1. 
# cela ne dépend pas de la valeur de x et y donc de l'entrée.  Pour calculer le gradient, le terme en c ne dépendant pas de x et y, on obtiendra toujours 1.

# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = 0.6*0-0.6*1-0.1 = -0.7 | après ReLU = 0
# Droite | score = -0.6*0+0.6*1-0.1 = 0.5 | après ReLU = 0.5

gauche = Neurone(0.6,-0.6,-0.1)
droite = Neurone(-0.6,0.6,-0.1)
sortie = Neurone(0.5,0.5,0.1)

def reseau(x, y):
    h_gauche = gauche(x, y).relu()
    h_droite = droite(x, y).relu()
    return sortie(h_gauche, h_droite)

assert isclose(reseau(0, 0).data, 0.1)
assert isclose(reseau(0, 1).data, 0.35)
assert isclose(reseau(1, 0).data, 0.35)
assert isclose(reseau(1, 1).data, 0.1)

exemples=[(0,0,0),(0,1,1),(1,0,1),(1,1,0)]

def perte()-> Value:
    somme=Value(0)
    for (x,y,cible) in exemples:
        somme+=(reseau(x,y)-cible)**2
    return somme

assert isclose(perte().data, 0.865)

perte().backward()
#print(sortie.c.data, sortie.c.grad) #on obtient 0.1 -2.1999999999999997


parametres=[gauche.parametres()[0],gauche.parametres()[1],gauche.parametres()[2],droite.parametres()[0],droite.parametres()[1],droite.parametres()[2],sortie.parametres()[0],sortie.parametres()[1],sortie.parametres()[2]]
#print(parametres)

def entraine(tours, pas):
    for _ in range(tours):
        for p in parametres:
            p.grad = 0
        total = perte()
        total.backward()
        for p in parametres:
            p.data = p.data - pas * p.grad

#print(perte().data)
entraine(100, 0.05)
#print(perte().data)  

# Q4 – Pertes après 100 tours (étape 6.4)
# Pas de 0    | perte = 0.8650000000000001
# Pas de 0,05 | perte = 8.154278912260162e-06
# Effet du pas nul sur les paramètres et la perte : aucun changement

print(reseau(0,0).data,reseau(0,1).data,reseau(1,0).data,reseau(1,1).data)

#on obtient maintenant : 0.0018054693168923453 0.9990569177223184 0.9990569177223183 0.0017651490285712584 ce qui est très proche de 0,1,1,0