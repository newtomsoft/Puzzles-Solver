from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer, Point, Rectangle


class PuzzLinkSashikazunePlayer(PlaywrightPlayer):
    game_name = "sashikazune"

    @staticmethod
    async def _get_painter_info(page) -> dict:
        return await page.evaluate("""
            () => {
                const painter = ui.puzzle.painter;
                const rect = painter.context.canvas.getBoundingClientRect();
                return {
                    x0: painter.x0,
                    y0: painter.y0,
                    bw: painter.bw,
                    bh: painter.bh,
                    canvasX: rect.x,
                    canvasY: rect.y,
                    cols: ui.puzzle.board.cols,
                    rows: ui.puzzle.board.rows,
                };
            }
        """)

    @staticmethod
    async def _draw_border(page, x, y, offset_x, offset_y):
        await page.mouse.move(x, y)
        await page.mouse.down()
        await page.mouse.move(x + offset_x, y + offset_y, steps=4)
        await page.mouse.up()

    async def play(self, solution) -> PlayStatus:
        page = self.browser.pages[0]
        await page.wait_for_selector("#divques svg", state="visible", timeout=30000)
        await page.wait_for_function("typeof ui !== 'undefined' && ui.puzzle && ui.puzzle.board")
        await page.evaluate("ui.puzzle.mouse.setInputMode('border')")

        video, viewport_rect = await self._get_data_video_viewport(page)
        painter_info = await self._get_painter_info(page)
        video_rect = None

        if viewport_rect is not None:
            board_left = painter_info["canvasX"] + painter_info["x0"]
            board_top = painter_info["canvasY"] + painter_info["y0"]
            board_right = board_left + painter_info["cols"] * 2 * painter_info["bw"]
            board_bottom = board_top + painter_info["rows"] * 2 * painter_info["bh"]
            video_rect = Rectangle(
                Point(int(board_left - painter_info["bw"]), int(board_top - painter_info["bh"])),
                Point(int(board_right + painter_info["bw"]), int(board_bottom + painter_info["bh"])),
            )

        rows = solution.rows_number
        cols = solution.columns_number
        for r in range(rows):
            for c in range(cols):
                value = solution.value(r, c)
                if c + 1 < cols and value != solution.value(r, c + 1):
                    x = painter_info["canvasX"] + painter_info["x0"] + (2 * c + 2) * painter_info["bw"]
                    y = painter_info["canvasY"] + painter_info["y0"] + (2 * r + 1) * painter_info["bh"]
                    await self._draw_border(page, x, y, 0, painter_info["bh"] / 2)

                if r + 1 < rows and value != solution.value(r + 1, c):
                    x = painter_info["canvasX"] + painter_info["x0"] + (2 * c + 1) * painter_info["bw"]
                    y = painter_info["canvasY"] + painter_info["y0"] + (2 * r + 2) * painter_info["bh"]
                    await self._draw_border(page, x, y, painter_info["bw"] / 2, 0)

        await self.close()
        if video is not None and video_rect is not None:
            await self._process_video(video, video_rect, 0)
        return PlayStatus.SUCCESS
