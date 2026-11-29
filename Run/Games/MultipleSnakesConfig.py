from GridPlayers.Penpa.PenpaMultipleSnakesPlayer import PenpaMultipleSnakesPlayer
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider
from Run.GameRegistry import GameRegistry
from Solvers.Puzzles.MultipleSnakes.MultipleSnakesSolver import MultipleSnakesSolver


def register():
    GameRegistry.register(
        r"https?://(?:www\.)?sortedpuzzles\.com/multiple-snakes-msnk-\d+-\d+p/?(?:\?.*)?$",
        PenpaMultipleSnakesGridProvider,
        PenpaMultipleSnakesPlayer,
    )(MultipleSnakesSolver)
    GameRegistry.register(
        r"https?://(?:www\.)?tinyurl\.com/MSNK-\d+-\d+P(?:$|[/?#]).*",
        PenpaMultipleSnakesGridProvider,
        PenpaMultipleSnakesPlayer,
    )(MultipleSnakesSolver)
    GameRegistry.register(
        r"https?://swaroopg92\.github\.io/penpa-edit(?:/|[?#]|$).*",
        PenpaMultipleSnakesGridProvider,
        PenpaMultipleSnakesPlayer,
        url_predicate=PenpaMultipleSnakesGridProvider.is_multiple_snakes_url,
    )(MultipleSnakesSolver)