# Sudoku

## Règles du jeu

Règles et astuces du Classic Sudoku

Le Sudoku est un puzzle logique qui se joue sur une grille 9x9, divisée en 9 grilles plus petites 3x3. Le but du jeu est de remplir les cases vides avec les chiffres de 1 à 9, de sorte que chaque ligne, colonne et grille 3x3 contienne chacun des nombres exactement une fois.

En d'autres termes, aucun nombre ne peut apparaître plus d'une fois dans une ligne, une colonne ou une grille 3x3.

Le jeu se joue en remplissant les cases vides avec les chiffres de 1 à 9. Certaines cases peuvent déjà être remplies, et le but du joueur est de terminer le puzzle en remplissant les cases restantes.

Il existe de nombreuses stratégies différentes pour résoudre les puzzles de Sudoku. Une stratégie courante consiste à commencer par les nombres déjà donnés et à les utiliser pour éliminer les nombres possibles des autres carrés. Par exemple, si un nombre n'apparaît qu'une seule fois dans une rangée, alors il doit s'agir du nombre manquant dans ce carré.

Une autre stratégie consiste à rechercher des tendances dans les nombres déjà donnés. Par exemple, si un nombre apparaît dans deux des trois lignes d'une grille 3x3, alors il doit également apparaître dans la troisième ligne.

Les puzzles de Sudoku peuvent être résolus à l'aide de divers outils, tels que des crayons et des gommes, des grilles de Sudoku et des solveurs de Sudoku en ligne.

Voici quelques conseils pour résoudre les puzzles de Sudoku :

Commencez par chercher des indices dans les numéros existants.

Recherchez des modèles dans les nombres.

Utilisez l'élimination pour exclure les nombres impossibles.

Soyez patient et persévérant. Les puzzles de Sudoku peuvent être difficiles, mais ils sont également très satisfaisants à résoudre.

## Tripod Sudoku

Variante où les régions ne sont pas dessinées : seuls les sommets marqués sont donnés. Un sommet marqué est le point de rencontre de trois frontières de régions ; les autres sommets en ont au plus deux. Les régions reconstruites doivent être connexes et contenir chacune les chiffres de 1 à N une seule fois, comme dans le Jigsaw Sudoku.

`TripodSudokuSolver(grid, tripod_points)` prend la grille de chiffres et un itérable de sommets `(row, column)` ou de `Position`. `get_solution()` renvoie le tuple `(grille de chiffres, bords des régions)` ; les régions se déduisent des bords.

Les liens SortedPuzzles `tripod-sudoku-tsud-*` et leurs redirections Penpa+ `tinyurl.com/TSUD-*` sont pris en charge par `PenpaTripodSudokuGridProvider` et `PenpaTripodSudokuPlayer` : le player trace les frontières reçues dans le tuple de solution, puis saisit les chiffres manquants.

## Vudoku

Variante arithmétique du Sudoku : en plus des contraintes classiques ligne/colonne/sous-carré, chaque marqueur « V » porte sur trois cases d'un même carré 2×2. L'une des trois valeurs doit être la somme des deux autres (ce qui couvre aussi le cas où le sommet du V vaut la différence des deux extrémités).

`VudokuSolver(grid, triplets)` prend la grille de chiffres et un itérable de triplets de coordonnées `(row, column)` ou de `Position`. Chaque triplet contient exactement trois coordonnées distinctes, appartenant au même carré 2×2, dans la grille et hors cases « outside ». `get_solution()` renvoie la grille de chiffres. Le solveur est enregistré sous le nom `vudoku` dans `Solvers/registry.py` (`solve("vudoku", grid, triplets=...)`).
