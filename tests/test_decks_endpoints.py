from tests.base import ApiTestCase


class DeckCardsTests(ApiTestCase):
    def test_deck_cards_returns_all_cards_for_deck(self):
        response = self.client.get('/api/decks/1/cards')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'id': 1, 'name': 'Lightning Bolt', 'num': 4, 'cardType': 'Instant',
             'board': 'md', 'imgUrl': 'bolt.png'},
            {'id': 2, 'name': 'Mountain', 'num': 20, 'cardType': 'Land',
             'board': 'md', 'imgUrl': 'mountain.png'},
            {'id': 3, 'name': 'Lightning Bolt', 'num': 2, 'cardType': 'Instant',
             'board': 'sb', 'imgUrl': 'bolt.png'},
        ])

    def test_deck_cards_404_when_deck_has_no_cards(self):
        response = self.client.get('/api/decks/999/cards')
        self.assertEqual(response.status_code, 404)

    def test_deck_cards_rejects_invalid_id(self):
        for path in ('/api/decks/0/cards', '/api/decks/abc/cards'):
            self.assertEqual(self.client.get(path).status_code, 422)
