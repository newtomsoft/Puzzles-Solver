from GridPlayers.Penpa.PenpaSuguruPlayer import PenpaSuguruPlayer
from GridProviders.Penpa.PenpaSuguruGridProvider import PenpaSuguruGridProvider
from Run.GameRegistry import GameRegistry
from Solvers.Puzzles.Suguru.SuguruSolver import SuguruSolver


def register():
    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit(?:/.*|[?#].*|$)",
        PenpaSuguruGridProvider,
        PenpaSuguruPlayer,
        url_predicate=PenpaSuguruGridProvider.is_suguru_url,
    )(SuguruSolver)