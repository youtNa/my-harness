import json
import pathlib
import sys
import unittest
from http.client import HTTPConnection

ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app import Handler, ROUTES  # noqa: E402

class MountainCatalogContract(unittest.TestCase):
    def test_seed_data_has_required_fields(self):
        self.assertGreaterEqual(len(ROUTES), 2)
        self.assertTrue({'id','name','region','difficulty','elevation_m','status'} <= ROUTES[0].keys())

    def test_api_contract_is_not_only_health(self):
        source = (ROOT / 'backend' / 'app.py').read_text()
        self.assertIn('/api/routes', source)
        self.assertIn('/api/climbs', source)

if __name__ == '__main__':
    unittest.main()
