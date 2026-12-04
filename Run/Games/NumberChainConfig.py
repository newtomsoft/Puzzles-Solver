from Solvers.Puzzles.NumberChain.NumberChainSolver import NumberChainSolver
from GridPlayers.GridPuzzle.GridPuzzleNumberChainPlayer import GridPuzzleNumberChainPlayer
from GridPlayers.Penpa.PenpaNumberChainPlayer import PenpaNumberChainPlayer
from GridProviders.GridPuzzle.GridPuzzleNumberChainGridProvider import GridPuzzleNumberChainGridProvider
from GridProviders.Penpa.PenpaNumberChainGridProvider import PenpaNumberChainGridProvider
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https://.*gridpuzzle\.com/number-chain", 
        GridPuzzleNumberChainGridProvider, 
        GridPuzzleNumberChainPlayer
    )(NumberChainSolver)

    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit(?:[/?#]|$).*",
        PenpaNumberChainGridProvider,
        PenpaNumberChainPlayer,
        url_predicate=PenpaNumberChainGridProvider.is_number_chain_url,
    )(NumberChainSolver)
