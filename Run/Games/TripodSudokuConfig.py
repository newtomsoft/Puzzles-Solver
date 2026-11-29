from GridPlayers.Penpa.PenpaTripodSudokuPlayer import PenpaTripodSudokuPlayer
from GridProviders.Penpa.PenpaTripodSudokuGridProvider import PenpaTripodSudokuGridProvider
from Run.GameRegistry import GameRegistry
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver


def register():
    GameRegistry.register(
        r"https?://(?:www\.)?sortedpuzzles\.com/tripod-sudoku-tsud-\d+-\d+p/?(?:\?.*)?$",
        PenpaTripodSudokuGridProvider,
        PenpaTripodSudokuPlayer,
    )(TripodSudokuSolver)
    GameRegistry.register(
        r"https?://tinyurl\.com/TSUD-\d+-\d+P(?:$|[/?#]).*",
        PenpaTripodSudokuGridProvider,
        PenpaTripodSudokuPlayer,
    )(TripodSudokuSolver)
    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit(?:/|[?#]|$).*",
        PenpaTripodSudokuGridProvider,
        PenpaTripodSudokuPlayer,
        url_predicate=PenpaTripodSudokuGridProvider.is_tripod_sudoku_url,
    )(TripodSudokuSolver)
