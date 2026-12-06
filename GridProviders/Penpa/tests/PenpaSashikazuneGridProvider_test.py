import base64
import unittest
import zlib

from Solvers.Board.Grid import Grid
from GridPlayers.Penpa.PenpaSashikazunePlayer import PenpaSashikazunePlayer
from GridProviders.Penpa.PenpaSashikazuneGridProvider import PenpaSashikazuneGridProvider
from Run.UrlPatternMatcher import UrlPatternMatcher
from Solvers.Puzzles.Sashikazune.SashikazuneSolver import SashikazuneSolver


class PenpaSashikazuneGridProviderTests(unittest.TestCase):
    def test_decodes_clues_from_penpa_data(self):
        data = "\n".join((
            "square,3,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"16":["1",1,"10"],"24":["2",1,"10"]},'
            'z1:{},zY:{},zF:{},z2:{},zT:[],z3:[],zD:[],z0:[],z5:[],zL:{},zE:{},zW:{},zC:{},z4:{},z6:[],z7:[]}',
        ))

        grid = PenpaSashikazuneGridProvider.get_grid_from_data(data)

        self.assertEqual(Grid([[1, None, None], [None, 2, None]]), grid)

    def test_recognizes_sashikazune_title_and_decodes_url(self):
        state = '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["3",1,"10"]},zY:{}}'
        data = "\n".join((
            "square,2,2,38,0,1,1,114,114,57,57,0,0,0,0,Title: Sashikazune [SAZU-1],Author: Test,,Rules",
            "[]",
            "[]",
            state,
        ))
        compressor = zlib.compressobj(wbits=-15)
        compressed = compressor.compress(data.encode("utf-8")) + compressor.flush()
        url = f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={base64.b64encode(compressed).decode('ascii')}"

        self.assertTrue(PenpaSashikazuneGridProvider.is_sashikazune_url(url))
        self.assertEqual(Grid([[3, None], [None, None]]), PenpaSashikazuneGridProvider.get_grid_from_url(url))

    def test_rejects_clues_outside_grid(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zN:{"35":["1",1,"10"]}}',
        ))

        with self.assertRaisesRegex(ValueError, "outside the puzzle grid"):
            PenpaSashikazuneGridProvider.get_grid_from_data(data)

    def test_penpa_sashikazune_url_resolves_to_its_solver_and_player(self):
        state = '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["1",1,"10"]},zY:{}}'
        data = "\n".join((
            "square,2,2,38,0,1,1,114,114,57,57,0,0,0,0,Title: Sashikazune [SAZU-1],Author: Test,,Rules",
            "[]",
            "[]",
            state,
        ))
        compressor = zlib.compressobj(wbits=-15)
        compressed = compressor.compress(data.encode("utf-8")) + compressor.flush()
        url = f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={base64.b64encode(compressed).decode('ascii')}"

        solver, grid_provider, grid_player = UrlPatternMatcher().get_components_for_url(url)

        self.assertIs(solver, SashikazuneSolver)
        self.assertIs(grid_provider, PenpaSashikazuneGridProvider)
        self.assertIs(grid_player, PenpaSashikazunePlayer)


if __name__ == "__main__":
    unittest.main()