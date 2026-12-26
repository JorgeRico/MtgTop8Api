import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as app_module
from queries.supabase import leagues as league_queries


TABLES = {
    'tournaments': [
        {'id': 1, 'date': '01/01/25', 'players': 64, 'idLeague': 7},
        {'id': 2, 'date': '15/06/25', 'players': 128, 'idLeague': 7},
        {'id': 3, 'date': '20/03/25', 'players': 32, 'idLeague': 7},
        {'id': 4, 'date': '10/10/25', 'players': 16, 'idLeague': 8},
    ],
    'players': [
        {'name': 'Alice', 'position': 1, 'idTournament': 1, 'decks': {'name': 'Boros Burn'}},
        {'name': 'Bob', 'position': 1, 'idTournament': 2, 'decks': {'name': 'Dimir Control'}},
        {'name': 'Carol', 'position': 1, 'idTournament': 3, 'decks': {'name': 'Mono Green'}},
        {'name': 'Dave', 'position': 2, 'idTournament': 2, 'decks': {'name': 'Red Aggro'}},
        {'name': 'Eve', 'position': 1, 'idTournament': 4, 'decks': {'name': 'Other League Deck'}},
    ],
}


class FakeRequest:
    def __init__(self, rows):
        self._rows = list(rows)

    def select(self, *args, **kwargs):
        return self

    def eq(self, column, value):
        self._rows = [row for row in self._rows if str(row.get(column)) == str(value)]
        return self

    def in_(self, column, values):
        self._rows = [row for row in self._rows if row.get(column) in values]
        return self

    def order(self, *args, **kwargs):
        return self

    def execute(self):
        return SimpleNamespace(data=list(self._rows), count=len(self._rows))


class FakeSupabase:
    def table(self, name):
        return FakeRequest(TABLES[name])


class FakeDb:
    async def getSupabase(self):
        return FakeSupabase()


class LeagueChampionsTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app_module.app)
        self.patcher = patch.object(league_queries, 'Db', FakeDb)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_champions_endpoint_returns_position_one_by_date_desc(self):
        response = self.client.get('/api/leagues/7/champions')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {
                'playerName': 'Bob',
                'deckName': 'Dimir Control',
                'tournamentDate': '15/06/25',
                'numPlayers': 128,
            },
            {
                'playerName': 'Carol',
                'deckName': 'Mono Green',
                'tournamentDate': '20/03/25',
                'numPlayers': 32,
            },
            {
                'playerName': 'Alice',
                'deckName': 'Boros Burn',
                'tournamentDate': '01/01/25',
                'numPlayers': 64,
            },
        ])

    def test_champions_endpoint_404_when_no_tournaments(self):
        response = self.client.get('/api/leagues/99/champions')

        self.assertEqual(response.status_code, 404)

    def test_champions_endpoint_rejects_invalid_id(self):
        response = self.client.get('/api/leagues/0/champions')

        self.assertEqual(response.status_code, 422)


if __name__ == '__main__':
    unittest.main()
