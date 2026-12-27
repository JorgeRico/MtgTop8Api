from tests.base import ApiTestCase


class LeagueEndpointsTests(ApiTestCase):
    def test_all_leagues_returns_active_ids_desc(self):
        response = self.client.get('/api/leagues/all')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.json()], [21, 20, 8, 7])

    def test_all_leagues_404_when_empty(self):
        self.reload_tables({'leagues': []})
        self.assertEqual(self.client.get('/api/leagues/all').status_code, 404)

    def test_home_returns_current_and_past_leagues(self):
        response = self.client.get('/api/leagues/home')

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual([row['id'] for row in body['current']], [8, 7])
        self.assertEqual(body['current'][0]['lastTournamentDate'], '10/05/25')
        self.assertEqual(body['current'][1]['lastTournamentDate'], '15/06/25')
        self.assertEqual([row['id'] for row in body['past']], [20, 21])

    def test_current_leagues_include_last_tournament_date(self):
        response = self.client.get('/api/leagues/current')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.json()], [8, 7])
        self.assertEqual(response.json()[1]['lastTournamentDate'], '15/06/25')

    def test_current_summary_counts_leagues_players_and_distinct_decks(self):
        response = self.client.get('/api/leagues/current/summary')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'activeLeagues': 2,
            'totalDecks': 4,
            'totalPlayers': 240,
        })

    def test_past_leagues_pagination_and_validation(self):
        first_page = self.client.get('/api/leagues/past?page=1&limit=1')
        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(first_page.json()['total'], 2)
        self.assertEqual([row['id'] for row in first_page.json()['leagues']], [20])

        second_page = self.client.get('/api/leagues/past?page=2&limit=1')
        self.assertEqual(second_page.status_code, 200)
        self.assertEqual([row['id'] for row in second_page.json()['leagues']], [21])

        for params in ('page=0', 'limit=0', 'limit=101', 'page=abc'):
            self.assertEqual(
                self.client.get(f'/api/leagues/past?{params}').status_code,
                422,
            )

    def test_past_leagues_v1_returns_tournament_counts_and_last_winner(self):
        response = self.client.get('/api/leagues/v1/past')

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body['total'], 2)
        self.assertEqual([row['id'] for row in body['leagues']], [20, 21])

        past_2024 = body['leagues'][0]
        self.assertEqual(past_2024['tournamentsCount'], 2)
        self.assertEqual(past_2024['totalPlayers'], 96)
        self.assertEqual(past_2024['winner'], {
            'tournamentId': 202,
            'tournamentName': 'T202',
            'playerId': 10,
            'playerName': 'Ivan',
            'idDeck': 2,
        })

        past_2023 = body['leagues'][1]
        self.assertEqual(past_2023['tournamentsCount'], 1)
        self.assertEqual(past_2023['totalPlayers'], 8)
        self.assertEqual(past_2023['winner']['tournamentId'], 301)
        self.assertIsNone(past_2023['winner']['playerName'])

    def test_past_leagues_v1_validates_query_params(self):
        self.assertEqual(self.client.get('/api/leagues/v1/past?page=0').status_code, 422)
        self.assertEqual(self.client.get('/api/leagues/v1/past?limit=101').status_code, 422)

    def test_league_info_and_average(self):
        info = self.client.get('/api/leagues/7')
        self.assertEqual(info.status_code, 200)
        self.assertEqual(info.json()['name'], 'Current Legacy')
        self.assertEqual(info.json()['lastTournamentDate'], '15/06/25')

        average = self.client.get('/api/leagues/7/average')
        self.assertEqual(average.status_code, 200)
        self.assertEqual(average.json(), {'average': 56})

    def test_league_info_and_average_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/leagues/999').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/999/average').status_code, 404)
        for path in ('/api/leagues/0', '/api/leagues/0/average'):
            self.assertEqual(self.client.get(path).status_code, 422)

    def test_league_tournaments_sorted_by_date_desc(self):
        response = self.client.get('/api/leagues/7/tournaments')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.json()], [102, 103, 101, 400])
        self.assertEqual(response.json()[0]['format'], 1)
        self.assertEqual(response.json()[0]['year'], 2025)
        self.assertEqual(response.json()[0]['leagueName'], 'Current Legacy')

    def test_league_tournaments_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/leagues/999/tournaments').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/0/tournaments').status_code, 422)

    def test_league_champions_ordered_by_date_desc(self):
        response = self.client.get('/api/leagues/7/champions')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'playerName': 'Dave', 'deckName': 'Dimir Control',
             'tournamentDate': '15/06/25', 'numPlayers': 128},
            {'playerName': 'Alice', 'deckName': 'Mono Green',
             'tournamentDate': '20/03/25', 'numPlayers': 32},
            {'playerName': 'Alice', 'deckName': 'Boros Burn',
             'tournamentDate': '01/01/25', 'numPlayers': 64},
        ])

    def test_league_champions_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/leagues/999/champions').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/0/champions').status_code, 422)

    def test_league_players_stats_groups_and_orders_results(self):
        response = self.client.get('/api/leagues/7/stats/players')

        self.assertEqual(response.status_code, 200)
        players = response.json()['players']
        self.assertEqual([row['name'] for row in players],
                         ['Alice', 'Bob', 'Carol', 'Dave', 'Eve'])
        self.assertEqual(players[0]['results'], [
            {'name': 'Alice', 'position': 1, 'tournament': 'T103',
             'tournamentDate': '20/03/25', 'deckName': 'Mono Green'},
            {'name': 'Alice', 'position': 1, 'tournament': 'T101',
             'tournamentDate': '01/01/25', 'deckName': 'Boros Burn'},
        ])
        # position 9 in T103 must be excluded (top-8 only)
        self.assertNotIn('Frank', [row['name'] for row in players])

    def test_league_players_stats_404_and_invalid_id(self):
        self.assertEqual(self.client.get('/api/leagues/999/stats/players').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/0/stats/players').status_code, 422)

    def test_league_stats_top_mainboard_sideboard(self):
        top = self.client.get('/api/leagues/7/stats/top')
        self.assertEqual(top.status_code, 200)
        self.assertEqual([(row['name'], row['num']) for row in top.json()['stats']], [
            ('Mountain', 38),
            ('Forest', 22),
            ('Lightning Bolt', 9),
            ('Counterspell', 6),
        ])

        mainboard = self.client.get('/api/leagues/7/stats/mainboard')
        self.assertEqual(mainboard.status_code, 200)
        self.assertEqual([(row['name'], row['num']) for row in mainboard.json()['stats']], [
            ('Mountain', 38),
            ('Forest', 22),
            ('Lightning Bolt', 7),
            ('Counterspell', 4),
        ])

        sideboard = self.client.get('/api/leagues/7/stats/sideboard')
        self.assertEqual(sideboard.status_code, 200)
        self.assertEqual([row['name'] for row in sideboard.json()['stats']],
                         ['Lightning Bolt', 'Counterspell'])

    def test_league_stats_404_on_empty_or_invalid_option(self):
        self.assertEqual(self.client.get('/api/leagues/999/stats/top').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/21/stats/top').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/7/stats/unknown').status_code, 404)
        self.assertEqual(self.client.get('/api/leagues/0/stats/top').status_code, 422)

    def test_league_card_type_stats_and_404(self):
        instant = self.client.get('/api/leagues/7/cards/Instant/stats')
        self.assertEqual(instant.status_code, 200)
        self.assertEqual([row['name'] for row in instant.json()['stats']],
                         ['Lightning Bolt', 'Counterspell'])

        land = self.client.get('/api/leagues/7/cards/Land/stats')
        self.assertEqual(land.status_code, 200)
        self.assertEqual([(row['name'], row['num']) for row in land.json()['stats']],
                         [('Mountain', 38), ('Forest', 22)])

        self.assertEqual(
            self.client.get('/api/leagues/7/cards/Planeswalker/stats').status_code,
            404,
        )
        self.assertEqual(
            self.client.get('/api/leagues/0/cards/Instant/stats').status_code,
            422,
        )
