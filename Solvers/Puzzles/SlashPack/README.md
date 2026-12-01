# Slash Pack

## Règles du jeu

Tracer des diagonales au centre de certaines cases pour diviser la grille en régions.

1. Une case contient au plus une diagonale, reliant deux coins opposés (`\` ou `/`).
2. Une case contenant un nombre ne peut pas contenir de diagonale.
3. Chaque région doit contenir exactement un exemplaire de chaque valeur présente sur la grille.
4. Un `?` peut être remplacé par n'importe quelle valeur présente ailleurs sur la grille.

## Modélisation

- **Étiquettes de région sur les bords** : chaque bord de case (y compris les bords extérieurs) porte une étiquette de région. Deux cases voisines partagent le même bord, donc la même étiquette : une région se propage automatiquement à travers les bords ouverts.
- **État d'une case** : `NONE` (les quatre étiquettes sont égales), `BACKSLASH` (haut = droite, bas = gauche, les deux valeurs diffèrent) ou `SLASH` (haut = gauche, bas = droite, les deux valeurs diffèrent).
- **Impasses** : à chaque sommet intérieur, le nombre de diagonales incidentes ne peut pas valoir 1.
- **Indices** : pour chaque étiquette et chaque valeur, la somme des cases portant cette valeur dans la région vaut exactement 1. Les `?` sont affectés à une valeur et une région par des variables d'affectation.
- **Connexité** : un flot entier par région garantit que toutes les cellules d'une même étiquette forment une seule composante connexe.

Le solveur est basé sur OR-Tools CP-SAT (`cp_model`). Il renvoie une `Grid` de `SlashPackCellType`.

## Support puzz.link

- `GridProviders/PuzzLink/PuzzLinkSlashPackGridProvider.py` décode l'URL `slashpack` (couche `number16` : nombres et `?`).
- `GridPlayers/PuzzLink/PuzzLinkSlashPackPlayer.py` joue la solution en glissant d'un coin à l'autre de chaque case : haut-gauche → bas-droite pour `\`, haut-droite → bas-gauche pour `/`.
- La route est enregistrée dans `Run/Games/SlashPackConfig.py`.

Exemple :

https://puzz.link/p?slashpack/10/10/h41g1h4h26g7g2g5k6j1h3h4g3k5g5g5i3i2g2g7i4i4i7g1h7k32h1g3g7g6g5h6g6

