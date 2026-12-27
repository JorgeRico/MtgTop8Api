import unittest
from datetime import datetime

from queries.supabase.leagues import LeagueQueries
from queries.supabase.tournaments import TournamentQueries
from tests.fakes import FakeSupabase
from tests.fixtures import make_tables


class RecordingRequest:
    """Wraps FakeRequest to record select strings for assertion."""

    def __init__(self, inner, log):
        self._inner = inner
        self._log = log

    def select(self, *args, **kwargs):
        self._log.append(','.join(args))
        self._inner.select(*args, **kwargs)
        return self

    def __getattr__(self, name):
        return getattr(self._inner, name)


class RecordingSupabase:
    def __init__(self, tables):
        self._supabase = FakeSupabase(tables)
        self.selects = []

    def table(self, name):
        return RecordingRequest(self._supabase.table(name), self.selects)


class QueryHelperTests(unittest.TestCase):
    def setUp(self):
        self.tables = make_tables()
        self.conn = RecordingSupabase(self.tables)

    def test_tournament_get_id_decks_selects_only_id_deck(self):
        result = TournamentQueries().getIdDecks(self.conn, 101)

        self.assertEqual(result, [1, 2, 3])
        self.assertEqual(self.conn.selects, ['idDeck'])

    def test_league_get_id_decks_skips_query_when_no_tournaments(self):
        queries = LeagueQueries()
        self.assertEqual(queries.getIdDecks(self.conn, []), [])
        self.assertEqual(self.conn.selects, [])

    def test_league_get_id_decks_returns_player_decks(self):
        result = LeagueQueries().getIdDecks(self.conn, [101, 102])

        self.assertEqual(result, [1, 2, 3, 2, 4])
        self.assertEqual(self.conn.selects, ['idDeck'])

    def test_group_and_reorder_data_aggregates_sorts_and_limits(self):
        rows = [
            {'name': 'Bolt', 'num': '2', 'imgUrl': 'a.png'},
            {'name': 'Mountain', 'num': '4', 'imgUrl': 'm.png'},
            {'name': 'Bolt', 'num': 3, 'imgUrl': 'b.png'},
            {'name': 'Counterspell', 'num': 5, 'imgUrl': 'c.png'},
        ]

        for queries in (TournamentQueries(), LeagueQueries()):
            with self.subTest(query=type(queries).__name__):
                group = (
                    queries.groupAndReorderData
                    if hasattr(queries, 'groupAndReorderData')
                    else queries._groupAndReorderData
                )
                self.assertEqual(
                    group(rows, 2),
                    [
                        {'name': 'Counterspell', 'num': 5, 'imgUrl': 'c.png'},
                        {'name': 'Bolt', 'num': 5, 'imgUrl': 'b.png'},
                    ],
                )
                self.assertEqual(group([], 10), [])
                self.assertEqual(group(None, 10), [])

    def test_parse_tournament_date(self):
        queries = LeagueQueries()
        self.assertEqual(
            queries._parse_tournament_date('15/06/25'),
            datetime(2025, 6, 15),
        )
        self.assertIsNone(queries._parse_tournament_date(''))
        self.assertIsNone(queries._parse_tournament_date(None))
        self.assertIsNone(queries._parse_tournament_date('not-a-date'))

    def test_summarize_tournaments_by_league(self):
        tournaments = [
            {'idLeague': 7, 'date': '01/01/25', 'players': 64},
            {'idLeague': 7, 'date': '15/06/25', 'players': 128},
            {'idLeague': 7, 'date': 'invalid', 'players': 10},
            {'idLeague': 8, 'date': None, 'players': 16},
            {'idLeague': 8, 'date': '10/05/25', 'players': 32},
        ]

        counts, players, last = LeagueQueries()._summarize_tournaments_by_league(tournaments)

        self.assertEqual(counts, {7: 3, 8: 2})
        self.assertEqual(players, {7: 202, 8: 48})
        self.assertEqual(last[7][1]['date'], '15/06/25')
        self.assertEqual(last[8][1]['date'], '10/05/25')
        self.assertEqual(
            LeagueQueries()._summarize_tournaments_by_league(None),
            ({}, {}, {}),
        )


if __name__ == '__main__':
    unittest.main()
