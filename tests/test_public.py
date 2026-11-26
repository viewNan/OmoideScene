import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('check_public', Path(__file__).resolve().parents[1] / 'scripts/check_public.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PublicFileChecks(unittest.TestCase):
    def test_private_files_are_rejected(self):
        for name in ['project_env/.env', '.env.production', 'project_env/ssl/server.key', 'project_env/app.log.1', 'project_env/uploadedImage/photo.jpg', 'project_env/texts_file.txt']:
            with self.subTest(name=name):
                self.assertTrue(list(checker.issues(name, b'')))

    def test_public_templates_and_assets_are_allowed(self):
        for name in ['project_env/.env.example', 'my_vue_app/public/brown.jpg']:
            self.assertEqual(list(checker.issues(name, b'')), [])

    def test_credentials_are_rejected_without_echoing_values(self):
        token = b'sk-' + b'x' * 30
        results = list(checker.issues('client.py', b'api_key = "' + token + b'"'))
        self.assertTrue(results)
        self.assertNotIn(token.decode(), str(results))
        self.assertTrue(list(checker.issues('client.py', b'key = "' + b'a' * 32 + b'"')))
        self.assertTrue(list(checker.issues('client.js', b'https://example.com/?sig=' + b'x' * 30)))

    def test_environment_lookup_is_allowed(self):
        self.assertEqual(list(checker.issues('client.py', b'api_key = require_env("OPENAI_API_KEY")')), [])


if __name__ == '__main__':
    unittest.main()
