from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer, Point, Rectangle


class PuzzLinkHitoriPlayer(PlaywrightPlayer):
    game_name = "hitori"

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
    def _cell_center(info, r, c):
        return (
            info['canvasX'] + info['x0'] + (c * 2 + 1) * info['bw'],
            info['canvasY'] + info['y0'] + (r * 2 + 1) * info['bh'],
        )

    async def play(self, solution) -> PlayStatus:
        page = self.browser.pages[0]
        await page.wait_for_selector("#divques svg", state="visible", timeout=30000)
        await page.wait_for_function("typeof ui !== 'undefined' && ui.puzzle && ui.puzzle.board")

        video, viewport_rect = await self._get_data_video_viewport(page)
        painter_info = await self._get_painter_info(page)
        video_rect = None

        if viewport_rect is not None:
            board_left = painter_info['canvasX'] + painter_info['x0']
            board_right = board_left + (painter_info['cols'] * 2 + 1) * painter_info['bw']
            x1 = int(board_left - painter_info['bw'])
            x2 = int(board_right + painter_info['bw'])
            video_rect = Rectangle(Point(x1, viewport_rect.y1), Point(x2, viewport_rect.y2))

        for position, value in solution:
            if not value:
                x, y = self._cell_center(painter_info, position.r, position.c)
                await page.mouse.click(x, y)

        await self.close()
        if video is not None and video_rect is not None:
            await self._process_video(video, video_rect, 0)
        return PlayStatus.SUCCESS