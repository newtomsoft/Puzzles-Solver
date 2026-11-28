from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaTripodSudokuGridProvider import PenpaTripodSudokuGridProvider
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver


class PenpaTripodSudokuPlayer(PlaywrightPlayer):
    game_name = "tripodsudoku"

    async def play(self, solution: Grid):
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid, tripod_points = PenpaTripodSudokuGridProvider.get_grid_from_url(page.url)
        solver = TripodSudokuSolver(puzzle_grid, tripod_points)
        solver.get_solution()
        regions = solver.get_region_solution()

        await page.evaluate("() => pu.mode_set('lineE')")
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        cell_width = canvas_box["width"] / (solution.columns_number + 1)
        cell_height = canvas_box["height"] / (solution.rows_number + 1)

        for row in range(solution.rows_number):
            for column in range(solution.columns_number):
                region = regions[row, column]
                if column + 1 < solution.columns_number and regions[row, column + 1] != region:
                    await self._drag(
                        page,
                        canvas_box["x"] + (column + 1.5) * cell_width,
                        canvas_box["y"] + (row + 0.5) * cell_height,
                        canvas_box["x"] + (column + 1.5) * cell_width,
                        canvas_box["y"] + (row + 1.5) * cell_height,
                    )
                if row + 1 < solution.rows_number and regions[row + 1, column] != region:
                    await self._drag(
                        page,
                        canvas_box["x"] + (column + 0.5) * cell_width,
                        canvas_box["y"] + (row + 1.5) * cell_height,
                        canvas_box["x"] + (column + 1.5) * cell_width,
                        canvas_box["y"] + (row + 1.5) * cell_height,
                    )

        await page.evaluate("() => pu.mode_set('number')")
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")
        cell_width = canvas_box["width"] / (solution.columns_number + 1)
        cell_height = canvas_box["height"] / (solution.rows_number + 1)
        for position, value in solution:
            if value and puzzle_grid[position] == -1:
                x = canvas_box["x"] + (position.c + 1) * cell_width
                y = canvas_box["y"] + (position.r + 1) * cell_height
                await page.mouse.click(x, y)
                await page.keyboard.press(str(value))

        await self.close()
        await self._process_video(video, rectangle)

    @staticmethod
    async def _drag(page, x1: float, y1: float, x2: float, y2: float):
        await page.mouse.move(x1, y1)
        await page.mouse.down()
        await page.mouse.move(x2, y2, steps=3)
        await page.mouse.up()
