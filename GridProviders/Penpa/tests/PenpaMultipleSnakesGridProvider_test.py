import base64
import zlib
from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider


class PenpaMultipleSnakesGridProviderTests(TestCase):
    def test_decodes_penpa_url(self):
        state = (
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},'
            'zN:{"21":["2",1,"1"],"29":["0",1,"1"],"37":["1",1,"1"],'
            '"42":["1",1,"1"],"43":["0",1,"1"],"44":["2",1,"1"]},'
            'z1:{},zY:{"18":[9,"circle_M",1],"36":[9,"circle_M",1]}}'
        )
        data = "\n".join(("square,4,4,38,0,1,1", "[]", "[]", state))
        compressor = zlib.compressobj(wbits=-15)
        compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
        puzzle_data = base64.b64encode(compressed_data).decode("ascii")
        url = f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"

        grid, row_sums, column_sums = PenpaMultipleSnakesGridProvider.get_grid_from_url(url)

        self.assertEqual(Grid([[1, 0, 0], [0, 0, 0], [0, 0, 1]]), grid)
        self.assertEqual([2, 0, 1], row_sums)
        self.assertEqual([1, 0, 2], column_sums)

    def test_follows_solve_online_link(self):
        html_page = '<a href="https://tinyurl.com/MSNK-3-003P">Solve Online</a>'

        url = PenpaMultipleSnakesGridProvider.get_solve_online_url(
            html_page,
            "https://sortedpuzzles.com/multiple-snakes-msnk-3-003p/",
        )

        self.assertEqual("https://tinyurl.com/MSNK-3-003P", url)

    def test_rejects_urls_without_penpa_data(self):
        with self.assertRaises(ValueError):
            PenpaMultipleSnakesGridProvider.get_grid_from_url("https://swaroopg92.github.io/penpa-edit/")