"""Base test case wiring the in-memory Supabase double into all query modules."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as app_module
from queries.supabase import decks as deck_queries
from queries.supabase import leagues as league_queries
from queries.supabase import players as player_queries
from queries.supabase import tournaments as tournament_queries
from routers import router_decks, router_leagues, router_players, router_tournaments
from tests.fakes import FakeDb
from tests.fixtures import make_tables


class ApiTestCase(unittest.TestCase):
    tables = None

    def setUp(self):
        for router in (router_decks, router_leagues, router_players, router_tournaments):
            router.cache.clear()
        self.reload_tables(self.tables)
        self.client = TestClient(app_module.app)

    def reload_tables(self, overrides=None):
        tables = make_tables(overrides)
        fake_db = type('ConfiguredFakeDb', (FakeDb,), {'tables': tables})

        for patcher in getattr(self, 'patches', []):
            patcher.stop()

        self.patches = [
            patch.object(deck_queries, 'Db', fake_db),
            patch.object(league_queries, 'Db', fake_db),
            patch.object(player_queries, 'Db', fake_db),
            patch.object(tournament_queries, 'Db', fake_db),
        ]
        for patcher in self.patches:
            patcher.start()
            self.addCleanup(patcher.stop)
