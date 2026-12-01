from Solvers.Puzzles.SlashPack.SlashPackSolver import SlashPackCellType
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer, Point, Rectangle


class PuzzLinkSlashPackPlayer(PlaywrightPlayer):
    game_name = "slashpack"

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

    async def play(self, solution) -> PlayStatus:
        page = self.browser.pages[0]
        await page.wait_for_selector('#divques svg', state='visible', timeout=30000)
        await page.wait_for_function("typeof ui !== 'undefined' && ui.puzzle && ui.puzzle.board")

        video, viewport_rect = await self._get_data_video_viewport(page)
        painter_info = await self._get_painter_info(page)

        video_rect = None
        if viewport_rect is not None:
            board_left = painter_info['canvasX'] + painter_info['x0']
            board_top = painter_info['canvasY'] + painter_info['y0']
            board_width = painter_info['cols'] * 2 * painter_info['bw']
            board_height = painter_info['rows'] * 2 * painter_info['bh']
            x1 = int(board_left - painter_info['bw'])
            y1 = int(board_top - painter_info['bh'])
            x2 = int(board_left + board_width + painter_info['bw'])
            y2 = int(board_top + board_height + painter_info['bh'])
            video_rect = Rectangle(Point(x1, y1), Point(x2, y2))

        for position, value in solution:
            if value not in (SlashPackCellType.BACKSLASH, SlashPackCellType.SLASH):
                continue

            left = painter_info['canvasX'] + painter_info['x0'] + 2 * position.c * painter_info['bw']
            top = painter_info['canvasY'] + painter_info['y0'] + 2 * position.r * painter_info['bh']
            width = 2 * painter_info['bw']
            height = 2 * painter_info['bh']
            inset = min(painter_info['bw'], painter_info['bh']) * 0.4

            if value == SlashPackCellType.BACKSLASH:
                start = (left + inset, top + inset)
                end = (left + width - inset, top + height - inset)
            else:
                start = (left + width - inset, top + inset)
                end = (left + inset, top + height - inset)

            await page.mouse.move(*start)
            await page.mouse.down()
            await page.mouse.move(*end, steps=4)
            await page.mouse.up()

        await self.close()
        await self._process_video(video, video_rect, 0)
        return PlayStatus.SUCCESS
