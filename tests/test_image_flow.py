"""Offline regression tests; no credentials, network or running Flask server."""
import ast
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]


def load_source(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def app_handler(name, namespace):
    tree = ast.parse((ROOT / 'project_env/app.py').read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    node.decorator_list = []
    exec(compile(ast.Module(body=[node], type_ignores=[]), 'app.py', 'exec'), namespace)
    return namespace[name]


class ImageFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.old_cwd = os.getcwd()
        os.chdir(self.temp.name)
        self.addCleanup(os.chdir, self.old_cwd)
        self.sdk = MagicMock()
        self.http = MagicMock()
        modules = patch.dict(sys.modules, {
            'config': SimpleNamespace(require_env=lambda name: 'test-only'),
            'openai': SimpleNamespace(OpenAI=lambda **kwargs: self.sdk),
            'requests': self.http,
        })
        modules.start()
        self.addCleanup(modules.stop)
        self.chat = load_source('test_chat', ROOT / 'project_env/ConnectOpenAI.py')
        sys.modules['ConnectOpenAI'] = self.chat
        self.images = load_source('test_images', ROOT / 'project_env/ImageGenerate.py')
        self.images.__file__ = str(Path(self.temp.name) / 'ImageGenerate.py')
        sys.modules['ImageGenerate'] = self.images

    def response(self):
        return SimpleNamespace(data=[SimpleNamespace(url='https://example.test/image')], model_dump=lambda: {})

    def test_input_prompt_reaches_image_model(self):
        self.images.imageGenerate('a river with cherry blossoms')
        self.assertEqual(self.sdk.images.generate.call_args.kwargs['prompt'], 'a river with cherry blossoms')

    def test_all_style_constraints_survive_a_long_prompt(self):
        for style, expected in [('black and white', 'strictly black and white'), ('brown tones', 'primarily use brown tones'), ('colorful', 'vibrant and colorful')]:
            with self.subTest(style=style):
                self.chat.runGPT = MagicMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='river scene ' * 200))]))
                self.chat.writeIntoFile = MagicMock()
                prompt = self.chat.gptGeneratePrompt('spring', style)
                self.images.imageGenerate = MagicMock(return_value=SimpleNamespace(data=[], model_dump=lambda: {}))
                self.images.connectOpenai(prompt)
                actual = self.images.imageGenerate.call_args.args[0]
                self.assertGreater(len(actual), 1000)
                self.assertIn(expected, actual)
                self.assertIn('river scene ' * 200, actual)

    def test_failed_download_does_not_register_an_image(self):
        self.images.imageGenerate = MagicMock(return_value=self.response())
        self.http.get.return_value = SimpleNamespace(status_code=503)
        self.assertEqual(self.images.connectOpenai('river'), [])
        self.assertEqual(self.images.image_file_names, [])
        self.assertEqual(self.images.image_chat_ranges, {})

    def test_successful_download_registers_a_real_file_and_range(self):
        self.chat.chat_history_user[:] = ['initial voice', 'more initial detail']
        self.images.imageGenerate = MagicMock(return_value=self.response())
        self.http.get.return_value = SimpleNamespace(status_code=200, content=b'image bytes')
        urls = self.images.connectOpenai('river', chat_start=0)
        name = self.images.image_file_names[0]
        self.assertTrue(urls[0].endswith(name))
        self.assertEqual((Path(self.temp.name) / 'downloadImageFromSDAPI' / name).read_bytes(), b'image bytes')
        self.assertEqual(self.images.image_captions(), [(name, self.chat.chat_history_user)])

    def test_delete_keeps_surviving_images_and_text_aligned(self):
        self.chat.chat_history_user[:] = ['a', 'b', 'c', 'd', 'e', 'f']
        for name, start in [('first.png', 0), ('middle.png', 2), ('last.png', 4)]:
            self.images.register_image(name, start)
        delete = app_handler('delete_image', {'ImageGenerate': self.images})
        self.assertEqual(delete({'filename': 'middle.png'}), {'success': True})
        self.assertEqual(self.images.image_captions(), [('first.png', ['a', 'b']), ('last.png', ['e', 'f'])])
        self.assertNotIn('middle.png', self.images.image_chat_ranges)
        self.assertFalse(delete({'filename': 'missing.png'})['success'])

    def test_pdf_handler_includes_initial_and_final_dialogue_without_overlap(self):
        self.chat.chat_history_user[:] = ['initial', 'same scene', 'new scene', 'last words']
        self.images.register_image('first.png', 0)
        self.images.register_image('last.png', 2)
        captions, pdf = MagicMock(), MagicMock()
        captions.add_text_to_image.side_effect = ['first_card.png', 'last_card.png']
        pdf.generate_PDF_with_image.return_value = 'example.pdf'
        finish = app_handler('finish_chat', {'ImageGenerate': self.images, 'AddTextToImage': captions, 'GeneratePDFwithImage': pdf, 'os': os, '__file__': self.images.__file__})
        self.assertEqual(finish(), {'files': ['example.pdf']})
        self.assertEqual([call.args[1] for call in captions.add_text_to_image.call_args_list], [['initial', 'same scene'], ['new scene', 'last words']])
        pdf.generate_PDF_with_image.assert_called_once_with(['first_card.png', 'last_card.png'])

    def test_empty_gallery_does_not_create_a_blank_pdf(self):
        pdf = MagicMock()
        finish = app_handler('finish_chat', {'ImageGenerate': self.images, 'GeneratePDFwithImage': pdf})
        self.assertEqual(finish()['files'], [])
        pdf.generate_PDF_with_image.assert_not_called()

    def test_chat_stores_processed_text_before_emitting_generation_context(self):
        self.chat.chat_history_user[:] = ['initial']
        self.chat.askQuestions = MagicMock(return_value='question')
        self.chat.gptGeneratePrompt = MagicMock(return_value='prompt')
        self.chat.checkRelevance = MagicMock(return_value='Image update needed.')
        def improve(text):
            self.chat.chat_history_user.append('processed words')
            return 'processed words'
        self.chat.improveSentences = improve
        emit = MagicMock()
        handler = app_handler('handle_user_chat_message', {'ConnectOpenAI': self.chat, 'emit': emit})
        handler({'text': 'raw words', 'style': 'colorful'})
        payload = emit.call_args.args[1]
        self.assertEqual(payload['chat_start'], 1)
        self.assertEqual(payload['improved_text'], 'processed words')
        self.assertEqual(self.chat.chat_history_user, ['initial', 'processed words'])

    def test_sd_integration_uses_the_same_registry(self):
        sd = load_source('test_sd', ROOT / 'project_env/ConnectSDAPI.py')
        self.assertIs(sd.image_file_names, self.images.image_file_names)
        self.assertIs(sd.register_image, self.images.register_image)


if __name__ == '__main__':
    unittest.main()
