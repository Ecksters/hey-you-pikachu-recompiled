"""Optional local handbook. Install Python-Markdown and run build.py first."""
import csv
import html
import json
from pathlib import Path
import re

import markdown

from sources import ARCHIVE, CACHE

DOCS = Path(__file__).resolve().parents[1]
PAGES = {'README':'Overview','records':'US records','hardware':'Hardware','joybus':'Joybus','sdk':'JP SDK',
         'implementation':'Integration','experiments':'US tests','sources':'Sources'}
TABLES = {
    'words':'US words', 'slots':'Dictionary slots', 'sets':'Word lists',
    'units-annotated':'Sound indices', 'unit-contexts':'Sound neighbors', 'repairs':'Repairs',
    'US-registrations':'US uploads', 'US-results':'US results', 'US-events':'US packets',
    'JP-registrations':'JP uploads', 'JP-results':'JP results', 'JP-events':'JP packets',
    'JP-kana':'JP Pikachu', 'JP-train':'JP train', 'JP-load-2-reconstructed':'JP inferred load'
}


def link(m):
    url = m[1]
    if url.startswith('archive/'):
        url = archive_link(url)
    elif url.endswith('.md') and url[:-3] in PAGES:
        url = '#'+url[:-3]
    elif url in ('units.csv','sets.csv'):
        url = '#data-'+('units-annotated' if url=='units.csv' else 'sets')
    elif url.startswith(('tools/', '../')):
        url = '../../docs/vru/'+url
    return f'href="{url}"'


def page(key):
    source = (DOCS/(key+'.md')).read_text(encoding='utf8')
    content = markdown.markdown(source, extensions=['tables','fenced_code'])
    return '<article id="'+key+'">'+re.sub(r'href="([^"]+)"',link,content)+'</article>'


def archive_link(url, inside=False):
    path, sep, fragment = url.partition('#')
    if inside and path.startswith('../') and path[3:-3] in PAGES and path.endswith('.md'):
        return '../index.html#' + path[3:-3]
    if path.endswith('.md'):
        return path[:-3] + '.html' + sep + fragment
    base = '../../../docs/vru/archive/' if inside else '../../docs/vru/'
    return base + url


def local_sources():
    """Render the static snapshots alongside the reader, linking original assets in the checkout."""
    output = CACHE / 'archive'
    output.mkdir(exist_ok=True)

    def resolve(match):
        attr, url = match.groups()
        if url.startswith(('#', 'https://', 'http://')):
            return match[0]
        target = archive_link(url, inside=True)
        return f'{attr}="{target}"'

    for source in ARCHIVE.glob('*.md'):
        body = markdown.markdown(source.read_text(encoding='utf8'), extensions=['tables'])
        body = re.sub(r'(href|src)="([^"]+)"', resolve, body)
        header = (f'<!doctype html><meta charset="utf-8"><title>{source.stem} | VRU archive</title>'
                  '<meta name="viewport" content="width=device-width, initial-scale=1">'
                  '<style>body{max-width:64rem;margin:2rem auto;padding:0 1rem;font:16px/1.55 system-ui}'
                  'img{max-width:100%}pre{overflow:auto;background:#f3f6fa;padding:1em}'
                  'table{border-collapse:collapse}td,th{border:1px solid #ccd;padding:.4em}</style>'
                  '<a href="../index.html#sources">Return to VRU guide</a>')
        (output / source.with_suffix('.html').name).write_text(header + body, encoding='utf8')
    return '<p><a href="archive/README.html">Browse offline source archive</a></p>'


def render():
    tables = {}
    for file in TABLES:
        with (CACHE/'derived'/(file+'.csv')).open(encoding='utf8', newline='') as f:
            tables[file] = list(csv.reader(f))
    nav = ''.join(f'<a href="#{k}">{v}</a>' for k,v in PAGES.items())
    opts = ''.join(f'<option value="{k}">{html.escape(v)}</option>' for k,v in TABLES.items())
    contents = ''.join(page(k) for k in PAGES)
    data = json.dumps(tables, ensure_ascii=False, separators=(',',':')).replace('<',r'\u003c')
    text = (DOCS/'tools/reader.html').read_text(encoding='utf8')
    text = text.replace('%%NAV%%',nav).replace('%%PAGES%%',contents).replace('%%OPTIONS%%',opts)
    text = text.replace('%%ORIGINALS%%',local_sources()).replace('%%DATA%%',data)
    (CACHE/'index.html').write_text(text,encoding='utf8')
    print(CACHE/'index.html')


if __name__ == '__main__':
    render()
