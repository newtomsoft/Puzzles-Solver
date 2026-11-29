from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider


class PenpaMultipleSnakesPlayer(PlaywrightPlayer):
    game_name = "multiple-snakes"

    async def play(self, solution: Grid) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        endpoint_grid, _, _ = PenpaMultipleSnakesGridProvider.get_grid_from_url(page.url)
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        cell_width = canvas_box["width"] / (solution.columns_number + 2)
        cell_height = canvas_box["height"] / (solution.rows_number + 2)

        for path in self._get_snake_paths(solution, endpoint_grid):
            for position in path:
                if endpoint_grid[position]:
                    continue
                x = canvas_box["x"] + (position.c + 1.5) * cell_width
                y = canvas_box["y"] + (position.r + 1.5) * cell_height
                await page.mouse.click(x, y)

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    def _get_snake_paths(solution: Grid, endpoint_grid: Grid) -> list[list[Position]]:
        if (solution.rows_number, solution.columns_number) != (endpoint_grid.rows_number, endpoint_grid.columns_number):
            raise ValueError("The solution and endpoint grids must have matching dimensions")

        occupied = {position for position, value in solution if value}
        endpoints = {position for position, value in endpoint_grid if value}
        if len(endpoints) < 2 or len(endpoints) % 2:
            raise ValueError("Multiple Snakes requires an even number of at least two endpoints")
        if not endpoints.issubset(occupied):
            raise ValueError("Every snake endpoint must be part of the solution")

        neighbors = {
            position: [neighbor for neighbor in position.neighbors() if neighbor in solution and neighbor in occupied]
            for position in occupied
        }
        remaining = set(occupied)
        paths = []

        while remaining:
            component = set()
            stack = [min(remaining)]
            while stack:
                position = stack.pop()
                if position in component:
                    continue
                component.add(position)
                stack.extend(neighbor for neighbor in neighbors[position] if neighbor not in component)

            component_endpoints = sorted(component & endpoints)
            if len(component_endpoints) != 2:
                raise ValueError("Each snake must connect exactly two endpoints")
            for position in component:
                expected_degree = 1 if position in endpoints else 2
                if len(neighbors[position]) != expected_degree:
                    raise ValueError("Each snake must form a non-branching path between its endpoints")

            start, end = component_endpoints
            path = [start]
            previous = None
            current = start
            while current != end:
                next_positions = [neighbor for neighbor in neighbors[current] if neighbor != previous]
                if len(next_positions) != 1:
                    raise ValueError("Could not order the snake from one endpoint to the other")
                previous, current = current, next_positions[0]
                if current in path:
                    raise ValueError("A snake path cannot contain a loop")
                path.append(current)

            if len(path) != len(component):
                raise ValueError("Each snake must form one continuous path between its endpoints")
            paths.append(path)
            remaining.difference_update(component)

        return paths