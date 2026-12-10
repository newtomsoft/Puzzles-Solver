from Solvers.Puzzles.Hitori.HitoriSolver import HitoriSolver
from GridPlayers.GridPuzzle.GridPuzzleHitoriPlayer import GridPuzzleHitoriPlayer
from GridPlayers.PuzzlesMobile.PuzzleHitoriPlayer import PuzzleHitoriPlayer
from GridPlayers.PuzzLink.PuzzLinkHitoriPlayer import PuzzLinkHitoriPlayer
from GridPlayers.Vuqq.VuqqHitoriPlayer import VuqqHitoriPlayer
from GridProviders.GridPuzzle.GridPuzzleHitoriGridProvider import GridPuzzleHitoriGridProvider
from GridProviders.PuzzlesMobile.PuzzleHitoriGridProvider import PuzzleHitoriGridProvider
from GridProviders.PuzzLink.PuzzLinkHitoriGridProvider import PuzzLinkHitoriGridProvider
from GridProviders.Vuqq.VuqqHitoriGridProvider import VuqqHitoriGridProvider
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https://.*gridpuzzle\.com/hitori",
        GridPuzzleHitoriGridProvider,
        GridPuzzleHitoriPlayer
    )(HitoriSolver)

    GameRegistry.register(
        r"https://.*\.puzzle-hitori\.com", 
        PuzzleHitoriGridProvider, 
        PuzzleHitoriPlayer
    )(HitoriSolver)

    GameRegistry.register(
        r"https://vuqq\.com/.*hitori/.*",
        VuqqHitoriGridProvider,
        VuqqHitoriPlayer
    )(HitoriSolver)

    GameRegistry.register(
        r"https://.*puzz\.link/.*hitori",
        PuzzLinkHitoriGridProvider,
        PuzzLinkHitoriPlayer
    )(HitoriSolver)