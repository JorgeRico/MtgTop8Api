from tests.base import ApiTestCase


class HealthTests(ApiTestCase):
    def test_health_returns_ok_message(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'message': 'It works !!!!'})

    def test_health_cors_headers(self):
        response = self.client.get('/health', headers={'Origin': 'http://localhost:3000'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers.get('access-control-allow-origin'),
            'http://localhost:3000',
        )
