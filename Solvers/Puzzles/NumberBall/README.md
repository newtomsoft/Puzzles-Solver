# Number Ball (Nanbaboru)

## Règles du jeu

Number Ball (ナンバーボール / Nanbaboru) est un puzzle logique créé par Naoki Inaba.

- Placez des boules numérotées de `1` à `N` (`max_number`) dans certaines cellules de la grille carrée.
- Chaque ligne et chaque colonne doit contenir exactement une fois chaque nombre de `1` à `N`.
- Une cellule contenant un cercle (`O`) doit obligatoirement recevoir un nombre.
- Une cellule contenant une croix (`X`) doit rester vide.
- Les autres cellules peuvent contenir un nombre ou rester vides.

## Encodage de la grille

- `1..N` (`int`) : boule numérotée donnée
- `'O'` (`NumberBallSolver.cell_circle`) : cercle vide (doit contenir un nombre)
- `'X'` (`NumberBallSolver.cell_cross`) : croix (ne peut pas contenir de nombre)
- `None` (`NumberBallSolver.cell_empty`) : cellule libre

## Exemple (5x5, nombres de 1 à 3)

Grille :
```
1 _ O _ _
_ _ O _ _
_ 3 _ X _
_ _ _ _ O
_ O O _ 2
```

Solution :
```
1 _ 2 3 _
3 _ 1 2 _
2 3 _ _ 1
_ 2 _ 1 3
_ 1 3 _ 2
```
