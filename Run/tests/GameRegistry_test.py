import base64
import os
import sys
import unittest
import zlib
from unittest.mock import AsyncMock, patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from Run.GameComponentFactory import GameComponentFactory
from Run.GameRegistry import GameRegistry
from GridPlayers.Penpa.PenpaLinesweeperPlayer import PenpaLinesweeperPlayer
from GridPlayers.Penpa.PenpaEuleroPlayer import PenpaEuleroPlayer
from GridPlayers.Penpa.PenpaNumberChainPlayer import PenpaNumberChainPlayer
from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider
from GridProviders.Penpa.PenpaEuleroGridProvider import PenpaEuleroGridProvider
from GridProviders.Penpa.PenpaLinesweeperGridProvider import PenpaLinesweeperGridProvider
from GridProviders.Penpa.PenpaNumberChainGridProvider import PenpaNumberChainGridProvider
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider
from GridProviders.Penpa.PenpaTripodSudokuGridProvider import PenpaTripodSudokuGridProvider
from GridProviders.PuzzLink.PuzzLinkAyeheyaGridProvider import PuzzLinkAyeheyaGridProvider
from GridProviders.PuzzLink.PuzzLinkHitoriGridProvider import PuzzLinkHitoriGridProvider
from GridProviders.Penpa.PenpaBricksGridProvider import PenpaBricksGridProvider
from GridProviders.PuzzLink.PuzzLinkRomaGridProvider import PuzzLinkRomaGridProvider
from GridProviders.PuzzLink.PuzzLinkSlashPackGridProvider import PuzzLinkSlashPackGridProvider
from GridPlayers.PuzzLink.PuzzLinkSlashPackPlayer import PuzzLinkSlashPackPlayer
from GridPlayers.PuzzLink.PuzzLinkHitoriPlayer import PuzzLinkHitoriPlayer
from GridPlayers.Penpa.PenpaBricksPlayer import PenpaBricksPlayer
from Solvers.Puzzles.MultipleSnakes.MultipleSnakesSolver import MultipleSnakesSolver
from Solvers.Puzzles.Hitori.HitoriSolver import HitoriSolver
from Solvers.Puzzles.Bricks.BricksSolver import BricksSolver
from Solvers.Puzzles.SlashPack.SlashPackSolver import SlashPackSolver
from Solvers.Puzzles.Linesweeper.LinesweeperSolver import LinesweeperSolver
from Solvers.Puzzles.Eulero.EuleroSolver import EuleroSolver
from Solvers.Puzzles.NumberChain.NumberChainSolver import NumberChainSolver
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver


def _penpa_url(title):
    data = f"square,6,6,38,0,1,1,266,266,144,144,0,0,0,0,Title: {title},Author: Test,,description"
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


# noinspection HttpUrlsUsage
class GameRegistryNormalizationTests(unittest.TestCase):
    def test_normalize_pzp_path(self):
        self.assertEqual(
            'https://puzz.link/p?roma/3/3/70og4a322c5',
            GameRegistry.normalize_url('http://pzv.jp/p?roma/3/3/70og4a322c5'),
        )

    def test_normalize_pzp_phtml_path(self):
        self.assertEqual(
            'https://puzz.link/p?akari/7/7/zzo',
            GameRegistry.normalize_url('http://pzv.jp/p.html?akari/7/7/zzo'),
        )

    def test_normalize_pzp_https_scheme(self):
        self.assertEqual(
            'https://puzz.link/p?sashigane/5/5/jm.o3khkgojm4',
            GameRegistry.normalize_url('https://pzv.jp/p?sashigane/5/5/jm.o3khkgojm4'),
        )

    def test_normalize_pzp_without_query(self):
        self.assertEqual('https://puzz.link/p', GameRegistry.normalize_url('http://pzv.jp/p'))

    def test_normalize_keeps_canonical_url(self):
        url = 'https://puzz.link/p?roma/3/3/70og4a322c5'
        self.assertEqual(url, GameRegistry.normalize_url(url))

    def test_normalize_keeps_other_domains(self):
        url = 'https://gridpuzzle.com/clouds/2674y'
        self.assertEqual(url, GameRegistry.normalize_url(url))


# noinspection HttpUrlsUsage
class GameRegistryRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from Run.UrlPatternMatcher import UrlPatternMatcher
        UrlPatternMatcher()

    def test_pzvjp_roma_url_routes_to_puzzlink_provider(self):
        _, provider, _ = GameRegistry.get_components_for_url('http://pzv.jp/p?roma/3/3/70og4a322c5')
        self.assertIs(provider, PuzzLinkRomaGridProvider)

    def test_pzvjp_phtml_ayeheya_url_routes_to_puzzlink_provider(self):
        _, provider, _ = GameRegistry.get_components_for_url(
            'http://pzv.jp/p.html?ayeheya/11/11/j7j1j1h1hi0i0i0i0papap0v003o03vvs000003vu000g3q3g3j'
        )
        self.assertIs(provider, PuzzLinkAyeheyaGridProvider)

    def test_puzzlink_hitori_url_routes_to_hitori_provider_and_player(self):
        solver, provider, player = GameRegistry.get_components_for_url(
            'https://puzz.link/p?hitori/10/10/37a76743717324513586a243a6417529397116a193916865773919275a4a9265488782a698a24a94658494a61a987a172469'
        )

        self.assertIs(solver, HitoriSolver)
        self.assertIs(provider, PuzzLinkHitoriGridProvider)
        self.assertIs(player, PuzzLinkHitoriPlayer)

    def test_puzzlink_slashpack_url_routes_to_slashpack(self):
        solver, provider, player = GameRegistry.get_components_for_url(
            'https://puzz.link/p?slashpack/10/10/h41g1h4h26g7g2g5k6j1h3h4g3k5g5g5i3i2g2g7i4i4i7g1h7k32h1g3g7g6g5h6g6'
        )

        self.assertIs(solver, SlashPackSolver)
        self.assertIs(provider, PuzzLinkSlashPackGridProvider)
        self.assertIs(player, PuzzLinkSlashPackPlayer)

    def test_penpa_bricks_url_routes_to_bricks_solver(self):
        solver, provider, player = GameRegistry.get_components_for_url(_penpa_url("Bricks [BRIC-2-012P]"))

        self.assertIs(solver, BricksSolver)
        self.assertIs(provider, PenpaBricksGridProvider)
        self.assertIs(player, PenpaBricksPlayer)

    def test_penpa_tripod_sudoku_url_routes_to_tripod_sudoku(self):
        solver, provider, _ = GameRegistry.get_components_for_url(_penpa_url("Tripod Sudoku [TSUD-3-013P]"))

        self.assertIs(solver, TripodSudokuSolver)
        self.assertIs(provider, PenpaTripodSudokuGridProvider)

    def test_penpa_multiple_snakes_url_routes_to_multiple_snakes(self):
        solver, provider, _ = GameRegistry.get_components_for_url(_penpa_url("Multiple Snakes [MSNK-3-013P]"))

        self.assertIs(solver, MultipleSnakesSolver)
        self.assertIs(provider, PenpaMultipleSnakesGridProvider)

    def test_penpa_linesweeper_url_routes_to_linesweeper(self):
        solver, provider, player = GameRegistry.get_components_for_url(_penpa_url("Linesweeper [LINE-5-010P]"))

        self.assertIs(solver, LinesweeperSolver)
        self.assertIs(provider, PenpaLinesweeperGridProvider)
        self.assertIs(player, PenpaLinesweeperPlayer)

    def test_penpa_eulero_url_routes_to_eulero_player(self):
        solver, provider, player = GameRegistry.get_components_for_url(_penpa_url("Eulero [EULE-1-001P]"))

        self.assertIs(solver, EuleroSolver)
        self.assertIs(provider, PenpaEuleroGridProvider)
        self.assertIs(player, PenpaEuleroPlayer)

    def test_penpa_number_chain_url_routes_to_number_chain(self):
        solver, provider, player = GameRegistry.get_components_for_url(_penpa_url("Number Chain [NCHN-2-012P]"))

        self.assertIs(solver, NumberChainSolver)
        self.assertIs(provider, PenpaNumberChainGridProvider)
        self.assertIs(player, PenpaNumberChainPlayer)


class GameComponentFactoryNormalizationTests(unittest.IsolatedAsyncioTestCase):
    # noinspection HttpUrlsUsage
    @patch.object(PlaywrightGridProvider, 'get_grid', new_callable=AsyncMock)
    async def test_factory_feeds_normalized_url_to_grid_provider(self, mock_get_grid):
        mock_get_grid.return_value = ('grid_data', None, None)
        factory = GameComponentFactory()
        _, _, _, _, _ = await factory.create_components_from_url('http://pzv.jp/p?roma/3/3/70og4a322c5')
        mock_get_grid.assert_awaited_once_with('https://puzz.link/p?roma/3/3/70og4a322c5')


if __name__ == '__main__':
    unittest.main()
