from Solvers.Puzzles.SlashPack.SlashPackSolver import SlashPackSolver
from GridPlayers.PuzzLink.PuzzLinkSlashPackPlayer import PuzzLinkSlashPackPlayer
from GridProviders.PuzzLink.PuzzLinkSlashPackGridProvider import PuzzLinkSlashPackGridProvider
from Run.GameRegistry import GameRegistry


def register():
    GameRegistry.register(
        r"https://.*puzz\.link/.*slashpack",
        PuzzLinkSlashPackGridProvider,
        PuzzLinkSlashPackPlayer
    )(SlashPackSolver)
