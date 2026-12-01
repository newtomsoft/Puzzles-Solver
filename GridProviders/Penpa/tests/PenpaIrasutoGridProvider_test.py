import base64
import zlib
from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaIrasutoGridProvider import PenpaIrasutoGridProvider


def _build_data(title="Irasuto [IRAS-1-001P]", state=None):
    if state is None:
        state = (
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},'
            'zS:{"18":4,"19":1,"26":0,"27":99},'
            'zN:{"20":["2",1,"1"],"29":["3",1,"1"]},zY:{},zF:{},z2:{}}'
        )
    header = (
        f"square,4,3,38,0,1,1,266,228,286,286,0,0,0,0,"
        f"Title: {title},Author: Test,,Rules"
    )
    return "\n".join((header, "[0,0,0,0]", "[]", state))


def _build_url(data):
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


class PenpaIrasutoGridProviderTests(TestCase):
    def test_decodes_clues_and_black_cells_from_penpa_data(self):
        numbers, colors = PenpaIrasutoGridProvider.get_grid_from_data(_build_data())

        self.assertEqual(Grid([
            [None, None, 2, None],
            [None, None, None, 3],
            [None, None, None, None],
        ]), numbers)
        self.assertEqual(Grid([
            ["b", "b", "w", "w"],
            ["w", "w", "w", "w"],
            ["w", "w", "w", "w"],
        ]), colors)

    def test_decodes_url_and_matches_irasuto_or_illustration_titles(self):
        irasuto_url = _build_url(_build_data())
        illustration_url = _build_url(_build_data(title="Illustration"))

        self.assertEqual(
            PenpaIrasutoGridProvider.get_grid_from_data(_build_data()),
            PenpaIrasutoGridProvider.get_grid_from_url(irasuto_url),
        )
        self.assertTrue(PenpaIrasutoGridProvider.is_irasuto_url(irasuto_url))
        self.assertTrue(PenpaIrasutoGridProvider.is_irasuto_url(illustration_url))
        self.assertFalse(PenpaIrasutoGridProvider.is_irasuto_url(
            _build_url(_build_data(title="Other puzzle"))
        ))
        with self.assertRaises(ValueError):
            PenpaIrasutoGridProvider.get_grid_from_url(
                _build_url(_build_data(title="Other puzzle"))
            )

    def test_rejects_colored_cells_outside_the_grid(self):
        data = _build_data(state=(
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{"42":4},'
            'zN:{},zY:{},zF:{},z2:{}}'
        ))

        with self.assertRaises(ValueError):
            PenpaIrasutoGridProvider.get_grid_from_data(data)
