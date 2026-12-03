"""Puzzle solver registry — maps puzzle names to solver classes."""

from Solvers.Puzzles.Akari.AkariSolver import AkariSolver
from Solvers.Puzzles.Aquarium.AquariumSolver import AquariumSolver
from Solvers.Puzzles.Araf.ArafSolver import ArafSolver
from Solvers.Puzzles.Arofuro.ArofuroSolver import ArofuroSolver
from Solvers.Puzzles.ArrowWeb.ArrowWebSolver import ArrowWebSolver
from Solvers.Puzzles.ArukoneNo2x2.ArukoneNo2x2Solver import ArukoneNo2x2Solver
from Solvers.Puzzles.Ayeheya.AyeheyaSolver import AyeheyaSolver
from Solvers.Puzzles.BalanceLoop.BalanceLoopSolver import BalanceLoopSolver
from Solvers.Puzzles.Bimaru.BimaruSolver import BimaruSolver
from Solvers.Puzzles.Binairo.BinairoSolver import BinairoSolver
from Solvers.Puzzles.BinairoPlus.BinairoPlusSolver import BinairoPlusSolver
from Solvers.Puzzles.BorderBlock.BorderBlockSolver import BorderBlockSolver
from Solvers.Puzzles.Bricks.BricksSolver import BricksSolver
from Solvers.Puzzles.Buraitoraito.BuraitoraitoSolver import BuraitoraitoSolver
from Solvers.Puzzles.Chocona.ChoconaSolver import ChoconaSolver
from Solvers.Puzzles.CirclesAndSquares.CirclesAndSquaresSolver import CirclesAndSquaresSolver
from Solvers.Puzzles.Clouds.CloudsSolver import CloudsSolver
from Solvers.Puzzles.Context.ContextSolver import ContextSolver
from Solvers.Puzzles.CornerLoop.CornerLoopSolver import CornerLoopSolver
from Solvers.Puzzles.Corral.CorralSolver import CorralSolver
from Solvers.Puzzles.CountryRoad.CountryRoadSolver import CountryRoadSolver
from Solvers.Puzzles.Creek.CreekSolver import CreekSolver
from Solvers.Puzzles.Deddoanguru.DeddoanguruSolver import DeddoanguruSolver
from Solvers.Puzzles.Detour.DetourSolver import DetourSolver
from Solvers.Puzzles.Dominosa.DominosaSolver import DominosaSolver
from Solvers.Puzzles.Doppelblock.DoppelblockSolver import DoppelblockSolver
from Solvers.Puzzles.DosunFuwari.DosunFuwariSolver import DosunFuwariSolver
from Solvers.Puzzles.DotchiLoop.DotchiLoopSolver import DotchiLoopSolver
from Solvers.Puzzles.DoubleMinesweeper.DoubleMinesweeperSolver import DoubleMinesweeperSolver
from Solvers.Puzzles.EverySecondTurn.EverySecondTurnSolver import EverySecondTurnSolver
from Solvers.Puzzles.Eulero.EuleroSolver import EuleroSolver
from Solvers.Puzzles.Factorism.FactorismSolver import FactorismSolver
from Solvers.Puzzles.Fillomino.FillominoSolver import FillominoSolver
from Solvers.Puzzles.FiveCells.FiveCellsSolver import FiveCellsSolver
from Solvers.Puzzles.Shiroku.ShirokuSolver import ShirokuSolver
from Solvers.Puzzles.Fobidoshi.FobidoshiSolver import FobidoshiSolver
from Solvers.Puzzles.Foseruzu.FoseruzuSolver import FoseruzuSolver
from Solvers.Puzzles.From1ToX.From1ToXSolver import From1ToXSolver
from Solvers.Puzzles.Fubuki.FubukiSolver import FubukiSolver
from Solvers.Puzzles.Futoshiki.FutoshikiSolver import FutoshikiSolver
from Solvers.Puzzles.Gappy.GappySolver import GappySolver
from Solvers.Puzzles.Geradeweg.GeradewegSolver import GeradewegSolver
from Solvers.Puzzles.Grades.GradesSolver import GradesSolver
from Solvers.Puzzles.GrandTour.GrandTourSolver import GrandTourSolver
from Solvers.Puzzles.Gyokuseki.GyokusekiSolver import GyokusekiSolver
from Solvers.Puzzles.Hakoiri.HakoiriSolver import HakoiriSolver
from Solvers.Puzzles.Heki.HekiSolver import HekiSolver
from Solvers.Puzzles.Herugolf.HerugolfSolver import HerugolfSolver
from Solvers.Puzzles.Hanare.HanareSolver import HanareSolver
from Solvers.Puzzles.Hashi.HashiSolver import HashiSolver
from Solvers.Puzzles.Heyablock.HeyablockSolver import HeyablockSolver
from Solvers.Puzzles.Heyawake.HeyawakeSolver import HeyawakeSolver
from Solvers.Puzzles.Hidoku.HidokuSolver import HidokuSolver
from Solvers.Puzzles.Hiroimono.HiroimonoSolver import HiroimonoSolver
from Solvers.Puzzles.Hitori.HitoriSolver import HitoriSolver
from Solvers.Puzzles.Ichimaga.IchimagaSolver import IchimagaSolver
from Solvers.Puzzles.Irasuto.IrasutoSolver import IrasutoSolver
from Solvers.Puzzles.Island.IslandSolver import IslandSolver
from Solvers.Puzzles.Kakurasu.KakurasuSolver import KakurasuSolver
from Solvers.Puzzles.Kakuro.KakuroSolver import KakuroSolver
from Solvers.Puzzles.KakuteruAnpu.KakuteruAnpuSolver import KakuteruAnpuSolver
from Solvers.Puzzles.Kanjo.KanjoSolver import KanjoSolver
from Solvers.Puzzles.Kazoku.KazokuSolver import KazokuSolver
from Solvers.Puzzles.Kemaru.KemaruSolver import KemaruSolver
from Solvers.Puzzles.KenKen.KenKenSolver import KenKenSolver
from Solvers.Puzzles.KinKonKan.KinKonKanSolver import KinKonKanSolver
from Solvers.Puzzles.Knossos.KnossosSolver import KnossosSolver
from Solvers.Puzzles.Koburin.KoburinSolver import KoburinSolver
from Solvers.Puzzles.KohiGyunyu.KohiGyunyuSolver import KohiGyunyuSolver
from Solvers.Puzzles.Konarupu.KonarupuSolver import KonarupuSolver
from Solvers.Puzzles.Kurodoko.KurodokoSolver import KurodokoSolver
from Solvers.Puzzles.Kuroshiro.KuroshiroSolver import KuroshiroSolver
from Solvers.Puzzles.Kuroshuto.KuroshutoSolver import KuroshutoSolver
from Solvers.Puzzles.Kurotto.KurottoSolver import KurottoSolver
from Solvers.Puzzles.Linesweeper.LinesweeperSolver import LinesweeperSolver
from Solvers.Puzzles.Lits.LitsSolver import LitsSolver
from Solvers.Puzzles.LookAir.LookAirSolver import LookAirSolver
from Solvers.Puzzles.Map.MapSolver import MapSolver
from Solvers.Puzzles.Marutaringu.MarutaringuSolver import MarutaringuSolver
from Solvers.Puzzles.Masyu.MasyuSolver import MasyuSolver
from Solvers.Puzzles.Mathrax.MathraxSolver import MathraxSolver
from Solvers.Puzzles.Meadows.MeadowsSolver import MeadowsSolver
from Solvers.Puzzles.MidLoop.MidLoopSolver import MidLoopSolver
from Solvers.Puzzles.Minesweeper.MinesweeperSolver import MinesweeperSolver
from Solvers.Puzzles.MinesweeperMosaic.MinesweeperMosaicSolver import MinesweeperMosaicSolver
from Solvers.Puzzles.Mintonette.MintonetteSolver_or_tools import MintonetteSolver
from Solvers.Puzzles.Mirukuti.MirukutiSolver import MirukutiSolver
from Solvers.Puzzles.Mirukuti.MirukutiTeaseSolver import MirukutiTeaseSolver
from Solvers.Puzzles.Miti.MitiSolver import MitiSolver
from Solvers.Puzzles.Mobiriti.MobiritiSolver import MobiritiSolver
from Solvers.Puzzles.Moonsun.MoonsunSolver import MoonsunSolver
from Solvers.Puzzles.MultipleSnakes.MultipleSnakesSolver import MultipleSnakesSolver
from Solvers.Puzzles.Nanro.NanroSolver import NanroSolver
from Solvers.Puzzles.Neighbours.NeighboursSolver import NeighboursSolver
from Solvers.Puzzles.No4InARow.No4InARowSolver import No4InARowSolver
from Solvers.Puzzles.Nondango.NondangoSolver import NondangoSolver
from Solvers.Puzzles.Nonogram.NonogramSolver import NonogramSolver
from Solvers.Puzzles.Norinori.NorinoriSolver import NorinoriSolver
from Solvers.Puzzles.NumberBall.NumberBallSolver import NumberBallSolver
from Solvers.Puzzles.NumberChain.NumberChainSolver import NumberChainSolver
from Solvers.Puzzles.NumberCross.NumberCrossSolver import NumberCrossSolver
from Solvers.Puzzles.NumberLink.NumberLinkSolver import NumberLinkSolver
from Solvers.Puzzles.Nuribou.NuribouSolver import NuribouSolver
from Solvers.Puzzles.Nurikabe.NurikabeSolver import NurikabeSolver
from Solvers.Puzzles.Obitaru.ObitaruSolver import ObitaruSolver
from Solvers.Puzzles.Pipelink.PipelinkSolver import PipelinkSolver
from Solvers.Puzzles.Pipes.PipesSolver import PipesSolver
from Solvers.Puzzles.PipesWrap.PipesWrapSolver import PipesWrapSolver
from Solvers.Puzzles.Purenrupu.PurenrupuSolver import PurenrupuSolver
from Solvers.Puzzles.Putteria.PutteriaSolver import PutteriaSolver
from Solvers.Puzzles.RabbitsAndTrees.RabbitsAndTreesSolver import RabbitsAndTreesSolver
from Solvers.Puzzles.RegionalYajilin.RegionalYajilinSolver import RegionalYajilinSolver
from Solvers.Puzzles.Renkatsu.RenkatsuSolver import RenkatsuSolver
from Solvers.Puzzles.Renzoku.RenzokuSolver import RenzokuSolver
from Solvers.Puzzles.Rimotoejji.RimotoejjiSolver import RimotoejjiSolver
from Solvers.Puzzles.RoundTrip.RoundTripSolver import RoundTripSolver
from Solvers.Puzzles.Sashigane.SashiganeSolver import SashiganeSolver
from Solvers.Puzzles.Sashikazune.SashikazuneSolver import SashikazuneSolver
from Solvers.Puzzles.SeeThrough.SeeThroughSolver import SeeThroughSolver
from Solvers.Puzzles.Shakashaka.ShakashakaSolver import ShakashakaSolver
from Solvers.Puzzles.SheepAndWolves.SheepAndWolvesSolver import SheepAndWolvesSolver
from Solvers.Puzzles.Shikaku.ShikakuSolver import ShikakuSolver
from Solvers.Puzzles.Shimaguni.ShimaguniSolver import ShimaguniSolver
from Solvers.Puzzles.Shingoki.ShingokiSolver import ShingokiSolver
from Solvers.Puzzles.Shirokuro.ShirokuroSolver import ShirokuroSolver
from Solvers.Puzzles.Skyscrapers.SkyscrapersSolver import SkyscrapersSolver
from Solvers.Puzzles.Slant.SlantSolver import SlantSolver
from Solvers.Puzzles.SlashPack.SlashPackSolver import SlashPackSolver
from Solvers.Puzzles.Snake.SnakeSolver import SnakeSolver
from Solvers.Puzzles.StarBattle.StarBattleSolver import StarBattleSolver
from Solvers.Puzzles.StarsAndArrows.StarsAndArrowsSolver import StarsAndArrowsSolver
from Solvers.Puzzles.Stitches.StitchesSolver import StitchesSolver
from Solvers.Puzzles.Str8ts.Str8tsSolver import Str8tsSolver
from Solvers.Puzzles.Yakazu.YakazuSolver import YakazuSolver
from Solvers.Puzzles.Sudoku.JigsawSudoku.JigsawSudokuSolver import JigsawSudokuSolver
from Solvers.Puzzles.Sudoku.KillerSudoku.KillerSudokuSolver import KillerSudokuSolver
from Solvers.Puzzles.Sudoku.Sudoku.SudokuSolver import SudokuSolver
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver
from Solvers.Puzzles.Sudoku.Vudoku.VudokuSolver import VudokuSolver
from Solvers.Puzzles.Summandum.SummandumSolver import SummandumSolver
from Solvers.Puzzles.Sumplete.SumpleteSolver import SumpleteSolver
from Solvers.Puzzles.Suriza.SurizaSolver import SurizaSolver
from Solvers.Puzzles.Sutoreto.SutoretoSolver import SutoretoSolver
from Solvers.Puzzles.Tapa.TapaSolver import TapaSolver
from Solvers.Puzzles.Tasukuea.TasukueaSolver import TasukueaSolver
from Solvers.Puzzles.Tatamibari.TatamibariSolver import TatamibariSolver
from Solvers.Puzzles.TentaiShow.TentaiShowSolver import TentaiShowSolver
from Solvers.Puzzles.Tents.TentsSolver import TentsSolver
from Solvers.Puzzles.Thermometers.ThermometersSolver import ThermometersSolver
from Solvers.Puzzles.TilePaint.TilePaintSolver import TilePaintSolver
from Solvers.Puzzles.Toichika.ToichikaSolver import ToichikaSolver
from Solvers.Puzzles.TraceNumbers.TraceNumbersSolver import TraceNumbersSolver
from Solvers.Puzzles.Trilogy.TrilogySolver import TrilogySolver
from Solvers.Puzzles.Usotatami.UsotatamiSolver import UsotatamiSolver
from Solvers.Puzzles.Vectors.VectorsSolver import VectorsSolver
from Solvers.Puzzles.Wamuzu.WamazuSolver import WamazuSolver
from Solvers.Puzzles.Yajikabe.YajilkabeSolver import YajikabeSolver
from Solvers.Puzzles.Yajilin.YajilinSolver import YajilinSolver
from Solvers.Puzzles.YinYang.YinYangSolver import YinYangSolver
from Solvers.Puzzles.Yonmasu.YonmasuSolver import YonmasuSolver
from Solvers.Puzzles.Zip.ZipSolver import ZipSolver

SlitherlinkSolver = SurizaSolver

SOLVERS: dict[str, type] = {
    "akari": AkariSolver,
    "aquarium": AquariumSolver,
    "araf": ArafSolver,
    "arofuro": ArofuroSolver,
    "arrowweb": ArrowWebSolver,
    "arukoneno2x2": ArukoneNo2x2Solver,
    "ayeheya": AyeheyaSolver,
    "balanceloop": BalanceLoopSolver,
    "bimaru": BimaruSolver,
    "binairo": BinairoSolver,
    "binairoplus": BinairoPlusSolver,
    "borderblock": BorderBlockSolver,
    "bricks": BricksSolver,
    "buraitoraito": BuraitoraitoSolver,
    "chocona": ChoconaSolver,
    "circlesandsquares": CirclesAndSquaresSolver,
    "clouds": CloudsSolver,
    "context": ContextSolver,
    "cornerloop": CornerLoopSolver,
    "corral": CorralSolver,
    "countryroad": CountryRoadSolver,
    "creek": CreekSolver,
    "deddoanguru": DeddoanguruSolver,
    "detour": DetourSolver,
    "dominosa": DominosaSolver,
    "doppelblock": DoppelblockSolver,
    "dosunfuwari": DosunFuwariSolver,
    "dotchiloop": DotchiLoopSolver,
    "doubleminesweeper": DoubleMinesweeperSolver,
    "everysecondturn": EverySecondTurnSolver,
    "eulero": EuleroSolver,
    "factorism": FactorismSolver,
    "fillomino": FillominoSolver,
    "fivecells": FiveCellsSolver,
    "fivesixonetwo": ShirokuSolver,
    "fobidoshi": FobidoshiSolver,
    "foseruzu": FoseruzuSolver,
    "from1tox": From1ToXSolver,
    "fubuki": FubukiSolver,
    "futoshiki": FutoshikiSolver,
    "gappy": GappySolver,
    "geradeweg": GeradewegSolver,
    "grades": GradesSolver,
    "grandtour": GrandTourSolver,
    "gyokuseki": GyokusekiSolver,
    "hakoiri": HakoiriSolver,
    "heki": HekiSolver,
    "herugolf": HerugolfSolver,
    "hanare": HanareSolver,
    "hashi": HashiSolver,
    "heyablock": HeyablockSolver,
    "heyawake": HeyawakeSolver,
    "hidoku": HidokuSolver,
    "hiroimono": HiroimonoSolver,
    "hitori": HitoriSolver,
    "ichimaga": IchimagaSolver,
    "irasuto": IrasutoSolver,
    "island": IslandSolver,
    "jigsawsudoku": JigsawSudokuSolver,
    "kakurasu": KakurasuSolver,
    "kakuro": KakuroSolver,
    "kakuteruanpu": KakuteruAnpuSolver,
    "kanjo": KanjoSolver,
    "kazoku": KazokuSolver,
    "kemaru": KemaruSolver,
    "kenken": KenKenSolver,
    "killersudoku": KillerSudokuSolver,
    "kinkonkan": KinKonKanSolver,
    "knossos": KnossosSolver,
    "koburin": KoburinSolver,
    "kohigyunyu": KohiGyunyuSolver,
    "konarupu": KonarupuSolver,
    "kurodoko": KurodokoSolver,
    "kuroshiro": KuroshiroSolver,
    "kuroshuto": KuroshutoSolver,
    "kurotto": KurottoSolver,
    "linesweeper": LinesweeperSolver,
    "lits": LitsSolver,
    "lookair": LookAirSolver,
    "map": MapSolver,
    "marutaringu": MarutaringuSolver,
    "masyu": MasyuSolver,
    "mathrax": MathraxSolver,
    "meadows": MeadowsSolver,
    "midloop": MidLoopSolver,
    "minesweeper": MinesweeperSolver,
    "minesweepermosaic": MinesweeperMosaicSolver,
    "mintonette": MintonetteSolver,
    "mirukuti": MirukutiSolver,
    "mirukutitease": MirukutiTeaseSolver,
    "miti": MitiSolver,
    "mobiriti": MobiritiSolver,
    "moonsun": MoonsunSolver,
    "multiplesnakes": MultipleSnakesSolver,
    "nanro": NanroSolver,
    "neighbours": NeighboursSolver,
    "no4inarow": No4InARowSolver,
    "nondango": NondangoSolver,
    "nonogram": NonogramSolver,
    "norinori": NorinoriSolver,
    "numberball": NumberBallSolver,
    "numberchain": NumberChainSolver,
    "numbercross": NumberCrossSolver,
    "numberlink": NumberLinkSolver,
    "nuribou": NuribouSolver,
    "nurikabe": NurikabeSolver,
    "obitaru": ObitaruSolver,
    "pipelink": PipelinkSolver,
    "pipes": PipesSolver,
    "pipeswrap": PipesWrapSolver,
    "purenrupu": PurenrupuSolver,
    "putteria": PutteriaSolver,
    "rabbitsandtrees": RabbitsAndTreesSolver,
    "regionalyajilin": RegionalYajilinSolver,
    "renkatsu": RenkatsuSolver,
    "renzoku": RenzokuSolver,
    "rimotoejji": RimotoejjiSolver,
    "roundtrip": RoundTripSolver,
    "sashigane": SashiganeSolver,
    "sashikazune": SashikazuneSolver,
    "seethrough": SeeThroughSolver,
    "shakashaka": ShakashakaSolver,
    "sheepandwolves": SheepAndWolvesSolver,
    "shikaku": ShikakuSolver,
    "shimaguni": ShimaguniSolver,
    "shingoki": ShingokiSolver,
    "shirokuro": ShirokuroSolver,
    "skyscrapers": SkyscrapersSolver,
    "slant": SlantSolver,
    "slashpack": SlashPackSolver,
    "slitherlink": SlitherlinkSolver,
    "snake": SnakeSolver,
    "starbattle": StarBattleSolver,
    "starsandarrows": StarsAndArrowsSolver,
    "stitches": StitchesSolver,
    "str8ts": Str8tsSolver,
    "yakazu": YakazuSolver,
    "sudoku": SudokuSolver,
    "summandum": SummandumSolver,
    "sumplete": SumpleteSolver,
    "suriza": SurizaSolver,
    "sutoreto": SutoretoSolver,
    "tapa": TapaSolver,
    "tasukuea": TasukueaSolver,
    "tatamibari": TatamibariSolver,
    "tentaishow": TentaiShowSolver,
    "tents": TentsSolver,
    "thermometers": ThermometersSolver,
    "tilepaint": TilePaintSolver,
    "toichika": ToichikaSolver,
    "tracenumbers": TraceNumbersSolver,
    "trilogy": TrilogySolver,
    "tripodsudoku": TripodSudokuSolver,
    "usotatami": UsotatamiSolver,
    "vectors": VectorsSolver,
    "vudoku": VudokuSolver,
    "wamazu": WamazuSolver,
    "yajilkabe": YajikabeSolver,
    "yajilin": YajilinSolver,
    "yinyang": YinYangSolver,
    "yonmasu": YonmasuSolver,
    "zip": ZipSolver,
}


def solve(puzzle_name: str, data, **kwargs):
    """Solve a puzzle by name.

    Args:
        puzzle_name: Lowercase puzzle name (e.g. "akari", "sudoku", "hashi").
        data: Data to pass to the solver constructor (Grid, dict, etc.).
        **kwargs: Additional arguments forwarded to the solver constructor.

    Returns:
        The puzzle solution (typically a Grid).
    """
    solver_class = SOLVERS[puzzle_name]
    solver = solver_class(data, **kwargs)
    return solver.get_solution()


def list_puzzles() -> list[str]:
    """Return sorted list of available puzzle names."""
    return sorted(SOLVERS.keys())
