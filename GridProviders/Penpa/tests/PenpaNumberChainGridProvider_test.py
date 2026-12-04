import base64
import unittest
import zlib

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaNumberChainGridProvider import PenpaNumberChainGridProvider

_NUMBER_CHAIN_URL = (
    "https://swaroopg92.github.io/penpa-edit/#m=solve&p="
    "vVTfc9o4EH7nr9D4tW7rH0DAM30gJOlNhnDkSi4XPExG2AI7ERaV5JCaSf/2riQ4/IPe9B7uxrCz/lbab9fSt+JrjjmxO/D4PduxXXg8r6f/bUf9Ds80lZQEaJyvF4SjYYLTDIXj4W/j9957x/Umc3uQy4TxAH1hXJIYTfJiVswoEbY9TQja7F/RiqcxilgmIYNAmc4n0JKzNXKRZChDkDmVAkWEUvEBqc04XaNUqGjM8RZhJNJsBblUmjTLWS4QTTNiskjYkG82UCUlSwlreAY+7FUByrbwwtNV8ndE5FECMSzBAIlOlGYRzWMiEMEQNEVWaiSvOJL0G2JZREyNkI2TSKINlgmKGezNGHBwJoRqh9AlYhwtcPQsORgEfDj7hjYszeQH+/erK3uJqSD29cPT+cXzYHs5+OtjZ+b7d+Plu6eL27un+P5P99ZJP3JnTHvZzeTinL77XMxuksELuSTdiWBRQgmOcTG7v36l2VVvlSzd4XUy7C1x5oivvWn/5fz206dWuD/UeSu0XMu2PPi71vx7MfquAX/e2hV/BLviMQjnb3Zxd3R7R/dLsAM7DnaW51iB3uhCHseaQ0ZXIZD3iHgK8cuIr3e1y1C7saivF5Vz+5qtW0Y0W3WRpuuVEUNXrsnvNSrwNV+nhLQ1XXlbu0nX1nT9MnJWL6Bt2MrdtU13TgnqaLpySR1Nd1ZGuvWSOpqtmqhJ1zF0JaRrTu7YL5yoq8/1QdsrbT1tp3DsduFre6Gto21H25Fec6ntvbZDbdvadvWaM3VxWq3QM4NGPZ1f89RNHSlhjhlfY2rBBbUEo48i50sckUctRyswCipHKpjRcQWijG2U4g8ZJM9rkTKWrjLGyTFSS0Ti1alSDqEKaFItGI9rFW0xpdVO9IyuQFHKI1qFJE8r75hztq0gaxhMFWCBJcx0kaSbaiaS1T6lxNUS8TOusa2Pn+OtZb1a+h/6tqeOblf0g2JgF5/N5TuMG7u4hWFyExRjNUtCC+4g3Mh1TmUaMcqAco/B3dIbPXAvj+69jitvuL/VDvjjgw7AfwDffKrHkUEmQVhMbUuRn+vtyrXW7AWqN8Wp94itF9BfaJW+EAxFaDWP2XN+EJESy8C0MPrFFiDJoQXlmhaU12jBdPbfdtCfv5nTcv7VvP8fZsTrXt+M/4PEj8E6fELogNa1fjp6Cv+JsEvROt5QsSq2KWRAT2gZ0LqcAWoqGsCGqAH7ia5V1rq0VVV1dSuqhsAVVVnj4bz1Aw=="
)


def _build_url(title="Number Chain [NCHN-2-012P]"):
    data = "\n".join((
        f"square,2,2,38,0,1,1,152,152,0,0,0,0,0,0,Title: {title},Author: Test,,Rules",
        "[0,0,0,0]",
        "[]",
        '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["1",1,"10"],"15":["2",1,"10"],'
        '"20":["2",1,"10"],"21":["4",1,"10"]},z1:{},zY:{},zF:{},z2:{}}',
    ))
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


class PenpaNumberChainGridProviderTests(unittest.TestCase):
    def test_decodes_number_chain_clues(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"14":["1",1,"10"],"15":["2",1,"10"],'
            '"20":["2",1,"10"],"21":["4",1,"10"]},z1:{},zY:{},zF:{},z2:{}}',
        ))

        self.assertEqual(Grid([[1, 2], [2, 4]]), PenpaNumberChainGridProvider.get_grid_from_data(data))

    def test_decodes_the_reference_number_chain_url(self):
        self.assertEqual(Grid([
            [1, 2, 3, 14, 3],
            [11, 6, 11, 8, 12],
            [14, 5, 2, 11, 9],
            [8, 13, 10, 4, 7],
            [2, 10, 13, 1, 15],
        ]), PenpaNumberChainGridProvider.get_grid_from_url(_NUMBER_CHAIN_URL))

    def test_matches_number_chain_penpa_title_only(self):
        self.assertTrue(PenpaNumberChainGridProvider.is_number_chain_url(_build_url()))
        self.assertFalse(PenpaNumberChainGridProvider.is_number_chain_url(_build_url("Number Cross")))

    def test_rejects_clues_outside_the_grid(self):
        data = "\n".join((
            "square,2,2,38,0,1,1",
            "[]",
            "[]",
            '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},zN:{"1000":["1",1,"10"]},z1:{},zY:{},zF:{},z2:{}}',
        ))

        with self.assertRaises(ValueError):
            PenpaNumberChainGridProvider.get_grid_from_data(data)


if __name__ == "__main__":
    unittest.main()
