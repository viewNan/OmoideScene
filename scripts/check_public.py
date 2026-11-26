"""Check the Git index without printing credential values; stdlib only."""
import ast
from pathlib import PurePosixPath
import re
import subprocess
import sys

PATTERNS = (
    rb"sk-[A-Za-z0-9_-]{16,}",
    rb"r8_[A-Za-z0-9]{20,}",
    rb"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"(?i)[?&](?:sig|token|api_key|access_token)=[A-Za-z0-9%_+/-]{12,}",
)
SECRET_NAME = re.compile(r"(?i)(?:api_?key|speech_key|^key$|token|password|secret)")


def issues(name, content):
    path = PurePosixPath(name)
    if (path.name.startswith('.env') and path.name != '.env.example') or path.suffix in {'.key', '.pem', '.crt', '.cert', '.p12', '.pfx', '.pyc'}:
        yield 'private configuration or key file'
    if any(part in {'uploadedImage', 'uploadedRecording', 'audio_cache', '__pycache__', 'downloadImage', 'downloadImageFromSDAPI', 'ImageWithText', 'ssl'} for part in path.parts):
        yield 'private runtime directory'
    if re.search(r'\.log(?:\.\d+)?$', name) or (name.startswith('project_env/') and (path.name.startswith('text') and path.suffix == '.txt' or path.name in {'SD_output.txt', 'urls_file.txt'})):
        yield 'runtime log or captured response'
    for pattern in PATTERNS:
        if re.search(pattern, content):
            yield 'credential pattern'
    if path.suffix == '.py':
        try:
            tree = ast.parse(content)
        except SyntaxError:
            yield 'invalid Python syntax'
            return
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) and len(node.value.value) >= 12:
                if any(SECRET_NAME.search(ast.unparse(target)) for target in node.targets):
                    yield f'hardcoded credential at line {node.lineno}'


def main():
    names = subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0')
    failures = []
    for name in filter(None, names):
        content = subprocess.check_output(['git', 'show', ':' + name])
        failures.extend(f'{name}: {issue}' for issue in issues(name, content))
    if failures:
        print('\n'.join(failures))
        return 1
    print(f'Public-file check passed ({sum(bool(n) for n in names)} files).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
