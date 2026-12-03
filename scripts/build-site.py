"""Build the static Pages artifact, injecting the shared GA4 entry into every HTML page."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LOADER = '<script defer src="/assets/js/analytics.js"></script>'


class ScriptSources(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.sources = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            self.sources.append(dict(attrs).get('src', ''))


def inject_analytics(text):
    sources = ScriptSources(text).sources
    if any('googletagmanager.com/' in src or 'google-analytics.com/' in src for src in sources) or re.search(r"\bgtag\s*\(", text):
        raise ValueError('Remove page-specific Google tags; use only the shared analytics entry.')
    count = sources.count('/assets/js/analytics.js')
    if count > 1:
        raise ValueError('Duplicate shared analytics loader.')
    if count == 0:
        text, replacements = re.subn(r'<head\b[^>]*>', lambda match: match.group() + '\n  ' + LOADER, text, count=1, flags=re.I)
        if replacements != 1:
            raise ValueError('HTML document needs a <head> for the shared analytics loader.')
    return text


def build(output):
    output.mkdir(parents=True, exist_ok=False)
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    pages = []
    for name in filter(None, paths):
        relative = Path(name)
        if name != '.nojekyll' and (relative.parts[0].startswith('.') or relative.parts[0] in {'scripts', 'tests', 'docs', 'README.md'}):
            continue
        source, target = ROOT / relative, output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative.suffix.lower() in {'.html', '.htm'}:
            target.write_text(inject_analytics(source.read_text()))
            pages.append(name)
        else:
            shutil.copyfile(source, target)
    if not (output / 'assets/js/analytics.js').is_file():
        raise ValueError('Shared analytics.js is missing from tracked files.')
    print(f'Built {len(pages)} HTML documents with one shared analytics entry each: {pages}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='New output directory (must not exist).')
    build(parser.parse_args().output.resolve())
