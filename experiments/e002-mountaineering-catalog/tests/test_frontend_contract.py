import pathlib
import unittest

ROOT = pathlib.Path(__file__).parents[1]

class FrontendContract(unittest.TestCase):
    def test_frontend_has_route_controls_and_api_client(self):
        source = (ROOT / 'frontend' / 'app.js').read_text()
        self.assertIn('fetch', source)
        self.assertIn('page', source)
        self.assertIn('route', source.lower())
        self.assertIn('climb', source.lower())

if __name__ == '__main__':
    unittest.main()
