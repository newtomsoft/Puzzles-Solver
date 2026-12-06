import base64
import unittest
import zlib

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaSuguruGridProvider import PenpaSuguruGridProvider
from GridPlayers.Penpa.PenpaSuguruPlayer import PenpaSuguruPlayer
from Run.UrlPatternMatcher import UrlPatternMatcher
from Solvers.Puzzles.Suguru.SuguruSolver import SuguruSolver


class PenpaSuguruGridProviderTests(unittest.TestCase):
    def test_extracts_clues_and_regions_from_penpa_data(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["1",1,"1"],"21":["2",1,"1"]},'
            'z1:{},zY:{},zF:{},z2:{},zT:[],z3:[],zD:[],z0:[],z5:[],zL:{},'
            'zE:{"49,50":2,"50,51":2},zW:{},zC:{},z4:{},z6:[],z7:[]}',
        ))

        clues_grid, regions_grid = PenpaSuguruGridProvider.get_grid_from_data(data)

        self.assertEqual(Grid([[1, None], [None, 2]]), clues_grid)
        self.assertEqual(Grid([[0, 0], [1, 1]]), regions_grid)

    def test_extracts_vertical_region_boundaries(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{},z1:{},zY:{},zF:{},z2:{},'
            'zT:[],z3:[],zD:[],z0:[],z5:[],zL:{},zE:{"44,50":2,"50,56":2},'
            'zW:{},zC:{},z4:{},z6:[],z7:[]}',
        ))

        _, regions_grid = PenpaSuguruGridProvider.get_grid_from_data(data)

        self.assertEqual(Grid([[0, 1], [0, 1]]), regions_grid)

    def test_recognizes_suguru_title_and_registers_its_components(self):
        puzzle = "square,2,2,38,0,1,1,Title: Suguru [SUGU-2-001S],Author: Test,,Rules"
        compressor = zlib.compressobj(wbits=-15)
        compressed = compressor.compress(puzzle.encode("utf-8")) + compressor.flush()
        url = f"https://swaroopg92.github.io/penpa-edit/?m=solve&p={base64.b64encode(compressed).decode('ascii')}"

        self.assertTrue(PenpaSuguruGridProvider.is_suguru_url(url))
        self.assertEqual(
            (SuguruSolver, PenpaSuguruGridProvider, PenpaSuguruPlayer),
            UrlPatternMatcher().get_components_for_url(url),
        )

    def test_rejects_non_square_penpa_grids(self):
        with self.assertRaisesRegex(ValueError, "Only square"):
            PenpaSuguruGridProvider.get_grid_from_data("hex,2,2\n[]")


if __name__ == "__main__":
    unittest.main()