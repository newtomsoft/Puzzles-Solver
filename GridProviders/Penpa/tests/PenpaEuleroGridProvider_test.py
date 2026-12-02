import base64
import zlib
from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaEuleroGridProvider import PenpaEuleroGridProvider


def _build_data(header="square,10,5,38,0,1,1,418,228,440,440,0,0,0,0,Title: Eulero [EULE-1-001P],Author: Test,,Rules"):
    state = (
        '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},'
        'zN:{"30":["D",1,"1"],"32":["E",1,"1"],"34":["C",1,"1"],'
        '"36":["B",1,"1"],"37":["4",1,"1"],"39":["5",1,"1"],'
        '"49":["5",1,"1"],"50":["D",1,"1"],"51":["2",1,"1"],'
        '"52":["C",1,"1"],"59":["2",1,"1"],"63":["1",1,"1"],'
        '"64":["E",1,"1"],"65":["5",1,"1"],"67":["3",1,"1"],'
        '"72":["C",1,"1"],"73":["5",1,"1"],"80":["D",1,"1"],'
        '"81":["4",1,"1"],"87":["1",1,"1"],"88":["D",1,"1"],'
        '"90":["A",1,"1"]},z1:{},zY:{},zF:{},z2:{}}'
    )
    return "\n".join((header, "[0,0,0,0]", "[]", state))


def _build_url(data):
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


class PenpaEuleroGridProviderTests(TestCase):
    def test_decodes_letter_digit_pairs_from_a_single_penpa_cell(self):
        state = (
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},'
            'zN:{"18":["A",1,"1"],"19":["2",1,"1"],"27":["B1",1,"1"]},'
            'z1:{},zY:{},zF:{},z2:{}}'
        )
        data = "\n".join(("square,4,4,38,0,1,1,190,190,27,27,0,0,0,0,Title: Eulero", state))

        self.assertEqual(Grid([
            [("A", None), (None, 2), (None, None)],
            [(None, None), ("B", 1), (None, None)],
            [(None, None), (None, None), (None, None)],
        ]), PenpaEuleroGridProvider.get_grid_from_data(data))

    def test_decodes_eulero_letters_and_digits_from_penpa_coordinates(self):
        grid = PenpaEuleroGridProvider.get_grid_from_data(_build_data())

        self.assertEqual(Grid([
            [("D", None), ("E", None), ("C", None), ("B", 4), (None, 5)],
            [(None, None), (None, None), (None, 5), ("D", 2), ("C", None)],
            [(None, 2), (None, None), (None, 1), ("E", 5), (None, 3)],
            [("C", 5), (None, None), (None, None), (None, None), ("D", 4)],
            [(None, 1), ("D", None), ("A", None), (None, None), (None, None)],
        ]), grid)

    def test_decodes_penpa_url_and_matches_eulero_title(self):
        url = _build_url(_build_data())

        self.assertEqual(PenpaEuleroGridProvider.get_grid_from_data(_build_data()),
                         PenpaEuleroGridProvider.get_grid_from_url(url))
        self.assertTrue(PenpaEuleroGridProvider.is_eulero_url(url))
        self.assertFalse(PenpaEuleroGridProvider.is_eulero_url(_build_url(
            _build_data().replace("Title: Eulero", "Title: Other")
        )))

    def test_rejects_non_eulero_grid_dimensions(self):
        with self.assertRaises(ValueError):
            PenpaEuleroGridProvider.get_grid_from_data(_build_data("square,9,5,38,0,1,1"))

    def test_rejects_clues_outside_the_grid(self):
        data = _build_data().replace('"30":["D",1,"1"]', '"1000":["D",1,"1"]')

        with self.assertRaises(ValueError):
            PenpaEuleroGridProvider.get_grid_from_data(data)