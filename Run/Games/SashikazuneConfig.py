from Solvers.Puzzles.Sashikazune.SashikazuneSolver import SashikazuneSolver
from GridProviders.GridPuzzle.GridPuzzleSashikazuneGridProvider import GridPuzzleSashikazuneGridProvider
from GridPlayers.GridPuzzle.GridPuzzleSashikazunePlayer import GridPuzzleSashikazunePlayer
from GridProviders.PuzzLink.PuzzLinkSashikazuneGridProvider import PuzzLinkSashikazuneGridProvider
from GridPlayers.PuzzLink.PuzzLinkSashikazunePlayer import PuzzLinkSashikazunePlayer
from GridProviders.Penpa.PenpaSashikazuneGridProvider import PenpaSashikazuneGridProvider
from GridPlayers.Penpa.PenpaSashikazunePlayer import PenpaSashikazunePlayer
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https://.*gridpuzzle\.com/sashikazune",
        GridPuzzleSashikazuneGridProvider,
        GridPuzzleSashikazunePlayer
    )(SashikazuneSolver)

    GameRegistry.register(
        r"https://.*puzz\.link/.*sashikazune",
        PuzzLinkSashikazuneGridProvider,
        PuzzLinkSashikazunePlayer
    )(SashikazuneSolver)

    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit/#m=solve&p=.*",
        PenpaSashikazuneGridProvider,
        PenpaSashikazunePlayer,
        url_predicate=PenpaSashikazuneGridProvider.is_sashikazune_url,
    )(SashikazuneSolver)
