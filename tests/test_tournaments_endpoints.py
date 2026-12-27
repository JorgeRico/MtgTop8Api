from tests.base import ApiTestCase


class TournamentEndpointsTests(ApiTestCase):
    def test_all_tournaments_returns_ids_desc(self):
        response = self.client.get('/api/tournaments/all')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.json()],
                         [400, 301, 202, 201, 104, 103, 102, 101])

    def test_all_tournaments_404_when_empty(self):
        self.reload_tables({'tournaments': []})
        self.assertEqual(self.client.get('/api/tournaments/all').status_code, 404)

    def test_tournament_info_maps_league_fields(self):
        response = self.client.get('/api/tournaments/101')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'id': 101,
            'name': 'T101',
            'date': '01/01/25',
            'idLeague': 7,
            'players': 64,
            'format': 1,
            'year': 2025,
            'leagueName': 'Current Legacy',
        })

    def test_tournament_info_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/tournaments/999').status_code, 404)
        for path in ('/api/tournaments/0', '/api/tournaments/abc'):
            self.assertEqual(self.client.get(path).status_code, 422)

    def test_tournament_players_ordered_by_position_with_deck_name(self):
        response = self.client.get('/api/tournaments/101/players')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'id': 1, 'name': 'Alice', 'position': 1, 'idDeck': 1, 'deckName': 'Boros Burn'},
            {'id': 2, 'name': 'Bob', 'position': 2, 'idDeck': 2, 'deckName': 'Dimir Control'},
            {'id': 3, 'name': 'Carol', 'position': 3, 'idDeck': 3, 'deckName': 'Mono Green'},
        ])

    def test_tournament_players_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/tournaments/400/players').status_code, 404)
        self.assertEqual(self.client.get('/api/tournaments/0/players').status_code, 422)

    def test_tournament_stats_top(self):
        response = self.client.get('/api/tournaments/101/stats/top')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['stats'], [
            {'name': 'Forest', 'num': 22, 'imgUrl': 'forest.png'},
            {'name': 'Mountain', 'num': 20, 'imgUrl': 'mountain.png'},
            {'name': 'Lightning Bolt', 'num': 9, 'imgUrl': 'bolt.png'},
            {'name': 'Counterspell', 'num': 6, 'imgUrl': 'counter.png'},
        ])

    def test_tournament_stats_mainboard_and_sideboard(self):
        mainboard = self.client.get('/api/tournaments/101/stats/mainboard')
        self.assertEqual(mainboard.status_code, 200)
        self.assertEqual(mainboard.json()['stats'], [
            {'name': 'Forest', 'num': 22, 'imgUrl': 'forest.png'},
            {'name': 'Mountain', 'num': 20, 'imgUrl': 'mountain.png'},
            {'name': 'Lightning Bolt', 'num': 7, 'imgUrl': 'bolt.png'},
            {'name': 'Counterspell', 'num': 4, 'imgUrl': 'counter.png'},
        ])

        sideboard = self.client.get('/api/tournaments/101/stats/sideboard')
        self.assertEqual(sideboard.status_code, 200)
        self.assertEqual([row['name'] for row in sideboard.json()['stats']],
                         ['Lightning Bolt', 'Counterspell'])
        self.assertTrue(all(row['num'] == 2 for row in sideboard.json()['stats']))

    def test_tournament_stats_404_on_empty_or_invalid_option(self):
        self.assertEqual(self.client.get('/api/tournaments/400/stats/top').status_code, 404)
        self.assertEqual(self.client.get('/api/tournaments/101/stats/unknown').status_code, 404)
        self.assertEqual(self.client.get('/api/tournaments/0/stats/top').status_code, 422)

    def test_tournament_card_type_stats(self):
        instant = self.client.get('/api/tournaments/101/cards/Instant/stats')
        self.assertEqual(instant.status_code, 200)
        self.assertEqual([row['name'] for row in instant.json()['stats']],
                         ['Lightning Bolt', 'Counterspell'])

        land = self.client.get('/api/tournaments/101/cards/Land/stats')
        self.assertEqual(land.status_code, 200)
        self.assertEqual([row['name'] for row in land.json()['stats']],
                         ['Forest', 'Mountain'])

    def test_tournament_card_type_stats_empty_returns_empty_stats(self):
        response = self.client.get('/api/tournaments/101/cards/Planeswalker/stats')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'stats': []})
