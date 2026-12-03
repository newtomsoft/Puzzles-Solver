import base64
import unittest
import zlib

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaBricksGridProvider import PenpaBricksGridProvider


class PenpaBricksGridProviderTests(unittest.TestCase):
    def test_decodes_clues_and_thick_brick_borders(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["1",1,"1"],"21":["2",1,"1"]},'
            'z1:{},zY:{},zT:[],z3:[],zD:[],z0:[],z5:[],zL:{},zE:{"49,50":2,"50,51":2},zW:{},zC:{},z4:{},z6:[],z7:[]}',
        ))

        numbers_grid, regions_grid = PenpaBricksGridProvider.get_grid_from_data(data)

        self.assertEqual(Grid([[1, None], [None, 2]]), numbers_grid)
        self.assertEqual({2, 2}, {len(region) for region in regions_grid.get_regions().values()})
        self.assertEqual(2, len(regions_grid.get_regions()))

    def test_recognizes_bricks_title_from_penpa_url(self):
        puzzle = "square,9,9,38,0,1,1,380,380,84,84,0,0,0,0,Title: Bricks [BRIC-2-012P],Author: Test,,Rules"
        compressor = zlib.compressobj(wbits=-15)
        compressed = compressor.compress(puzzle.encode("utf-8")) + compressor.flush()
        url = f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={base64.b64encode(compressed).decode('ascii')}"

        self.assertTrue(PenpaBricksGridProvider.is_bricks_url(url))


if __name__ == "__main__":
    unittest.main()