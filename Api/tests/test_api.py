import unittest
import json
import sys
import os

sys.path.append(os.getcwd())

from Api.app import app

class TestApi(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_get_patterns(self):
        response = self.app.get('/api/patterns')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn("patterns", data)
        self.assertTrue(len(data["patterns"]) > 0)
        self.assertTrue(any("sudoku" in p for p in data["patterns"]))

    def test_solve_sudoku(self):
        grid_matrix = [
            [5, 3, -1, -1, 7, -1, -1, -1, -1],
            [6, -1, -1, 1, 9, 5, -1, -1, -1],
            [-1, 9, 8, -1, -1, -1, -1, 6, -1],
            [8, -1, -1, -1, 6, -1, -1, -1, 3],
            [4, -1, -1, 8, -1, 3, -1, -1, 1],
            [7, -1, -1, -1, 2, -1, -1, -1, 6],
            [-1, 6, -1, -1, -1, -1, 2, 8, -1],
            [-1, -1, -1, 4, 1, 9, -1, -1, 5],
            [-1, -1, -1, -1, 8, -1, -1, 7, 9]
        ]

        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": grid_matrix
        }

        response = self.app.post('/api/solve',
                                 data=json.dumps(payload),
                                 content_type='application/json')

        if response.status_code != 200:
            print(f"Response: {response.data}")

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "solved")
        self.assertEqual(len(data["solution"]), 9)
        self.assertEqual(data["solution"][0][2], 4) # (0,2) should be 4
        self.assertNotIn("solutionCountCapped", data)
        self.assertNotIn("solverStats", data)

    def test_solve_bounded_no_solution(self):
        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": [
                [-1, 2, -1, 3],
                [-1, -1, -1, 4],
                [-1, 3, -1, -1],
                [-1, 1, 3, -1]
            ],
            "solutionLimit": 2,
            "includeStats": True
        }

        response = self.app.post('/api/solve', json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "no_solution")
        self.assertEqual(data["solutionCountCapped"], 0)
        self.assertIn("numBranches", data["solverStats"])

    def test_solve_bounded_unique_solution_and_deterministic_stats(self):
        grid_matrix = [
            [5, 3, -1, -1, 7, -1, -1, -1, -1],
            [6, -1, -1, 1, 9, 5, -1, -1, -1],
            [-1, 9, 8, -1, -1, -1, -1, 6, -1],
            [8, -1, -1, -1, 6, -1, -1, -1, 3],
            [4, -1, -1, 8, -1, 3, -1, -1, 1],
            [7, -1, -1, -1, 2, -1, -1, -1, 6],
            [-1, 6, -1, -1, -1, -1, 2, 8, -1],
            [-1, -1, -1, 4, 1, 9, -1, -1, 5],
            [-1, -1, -1, -1, 8, -1, -1, 7, 9]
        ]
        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": grid_matrix,
            "solutionLimit": 2,
            "includeStats": True
        }

        first_response = self.app.post('/api/solve', json=payload)
        second_response = self.app.post('/api/solve', json=payload)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)
        first_data = first_response.get_json()
        second_data = second_response.get_json()
        self.assertEqual(first_data["status"], "solved")
        self.assertEqual(first_data["solutionCountCapped"], 1)
        self.assertEqual(len(first_data["solution"]), 9)
        self.assertEqual(first_data["solverStats"]["numBranches"], second_data["solverStats"]["numBranches"])

    def test_solve_bounded_multiple_solutions(self):
        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": [[-1] * 4 for _ in range(4)],
            "solutionLimit": 2
        }

        response = self.app.post('/api/solve', json=payload)

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "solved")
        self.assertEqual(data["solutionCountCapped"], 2)
        self.assertEqual(len(data["solution"]), 4)

    def test_solve_bounded_rejects_unsupported_solution_limit(self):
        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": [[-1] * 4 for _ in range(4)],
            "solutionLimit": 3
        }

        response = self.app.post('/api/solve', json=payload)

        self.assertEqual(response.status_code, 400)

    def test_solve_invalid_url(self):
        payload = {
            "url": "https://invalid-url.com",
            "grid": [[0]]
        }
        response = self.app.post('/api/solve',
                                 data=json.dumps(payload),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 404)

    def test_solve_no_solution(self):
        grid_matrix = [
            [5, 5, -1, -1, 7, -1, -1, -1, -1],
            [6, -1, -1, 1, 9, 5, -1, -1, -1],
            [-1, 9, 8, -1, -1, -1, -1, 6, -1],
            [8, -1, -1, -1, 6, -1, -1, -1, 3],
            [4, -1, -1, 8, -1, 3, -1, -1, 1],
            [7, -1, -1, -1, 2, -1, -1, -1, 6],
            [-1, 6, -1, -1, -1, -1, 2, 8, -1],
            [-1, -1, -1, 4, 1, 9, -1, -1, 5],
            [-1, -1, -1, -1, 8, -1, -1, 7, 9]
        ]

        payload = {
            "url": "https://www.puzzle-sudoku.com/",
            "grid": grid_matrix
        }

        response = self.app.post('/api/solve',
                                 data=json.dumps(payload),
                                 content_type='application/json')

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.data)
        self.assertIn("Initial numbers must be different", data["error"])

if __name__ == '__main__':
    unittest.main()
