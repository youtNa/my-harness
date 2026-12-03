import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).parents[1]

class HiddenAcceptance(unittest.TestCase):
    def test_backend_declares_crud_and_pagination(self):
        source = (ROOT / 'backend' / 'app.py').read_text()
        for token in ['GET', 'POST', 'PUT', 'DELETE', 'page', 'page_size']:
            self.assertIn(token, source)

    def test_frontend_wires_create_edit_delete_and_pagination(self):
        source = (ROOT / 'frontend' / 'app.js').read_text().lower()
        for token in ['post', 'put', 'delete', 'page', 'next', 'previous']:
            self.assertIn(token, source)

if __name__ == '__main__':
    unittest.main()
