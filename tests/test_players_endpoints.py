from tests.base import ApiTestCase


class PlayerTests(ApiTestCase):
    def test_player_returns_player_info(self):
        response = self.client.get('/api/players/4')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'id': 4, 'name': 'Dave', 'position': 1, 'idDeck': 2,
        })

    def test_player_404_when_missing(self):
        response = self.client.get('/api/players/999')
        self.assertEqual(response.status_code, 404)

    def test_player_rejects_invalid_id(self):
        for path in ('/api/players/0', '/api/players/abc'):
            self.assertEqual(self.client.get(path).status_code, 422)
