from GridPlayers.Penpa.PenpaEuleroPlayer import PenpaEuleroPlayer
from GridProviders.Penpa.PenpaEuleroGridProvider import PenpaEuleroGridProvider
from Run.GameRegistry import GameRegistry
from Solvers.Puzzles.Eulero.EuleroSolver import EuleroSolver


def register():
    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit(?:/|[?#]|$)(?:.*)",
        PenpaEuleroGridProvider,
        PenpaEuleroPlayer,
        url_predicate=PenpaEuleroGridProvider.is_eulero_url,
    )(EuleroSolver)