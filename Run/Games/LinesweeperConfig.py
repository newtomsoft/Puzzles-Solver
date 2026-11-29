from Solvers.Puzzles.Linesweeper.LinesweeperSolver import LinesweeperSolver
from GridPlayers.GridPuzzle.GridPuzzleLinesweeperPlayer import GridPuzzleLinesweeperPlayer
from GridPlayers.Penpa.PenpaLinesweeperPlayer import PenpaLinesweeperPlayer
from GridProviders.GridPuzzle.GridPuzzleLinesweeperGridProvider import GridPuzzleLinesweeperGridProvider
from GridProviders.Penpa.PenpaLinesweeperGridProvider import PenpaLinesweeperGridProvider
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https://.*gridpuzzle\.com/linesweeper", 
        GridPuzzleLinesweeperGridProvider, 
        GridPuzzleLinesweeperPlayer
    )(LinesweeperSolver)
    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit/#.*",
        PenpaLinesweeperGridProvider,
        PenpaLinesweeperPlayer,
        url_predicate=PenpaLinesweeperGridProvider.is_linesweeper_url,
    )(LinesweeperSolver)