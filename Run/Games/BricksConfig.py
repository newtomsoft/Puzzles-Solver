from Solvers.Puzzles.Bricks.BricksSolver import BricksSolver
from GridPlayers.Penpa.PenpaBricksPlayer import PenpaBricksPlayer
from GridProviders.Penpa.PenpaBricksGridProvider import PenpaBricksGridProvider
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https?://(?:www\.)?swaroopg92\.github\.io/penpa-edit(?:/.*|[?#].*|$)",
        PenpaBricksGridProvider,
        PenpaBricksPlayer,
        url_predicate=PenpaBricksGridProvider.is_bricks_url,
    )(BricksSolver)