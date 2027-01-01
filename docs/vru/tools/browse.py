"""Optional local handbook. Install Python-Markdown and run build.py first."""
import csv
import html
import json
from pathlib import Path
import re

import markdown

from sources import CACHE, PASTES, FUNCTIONS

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
    if url.endswith('.md') and url[:-3] in PAGES:
        url = '#'+url[:-3]
    elif url in ('units.csv','sets.csv'):
        url = '#data-'+('units-annotated' if url=='units.csv' else 'sets')
    elif url.startswith(('tools/','../../')) and not url.startswith('../../hardware/'):
        url = '../../docs/vru/'+url
    return f'href="{url}"'


def page(key):
    source = (DOCS/(key+'.md')).read_text(encoding='utf8')
    content = markdown.markdown(source, extensions=['tables','fenced_code'])
    return '<article id="'+key+'">'+re.sub(r'href="([^"]+)"',link,content)+'</article>'


def local_sources():
    links = {'pro-man/pro26/26-08.html':'Manual and diagrams', 'joybus.html':'Console Protocols snapshot'}
    links.update({k+'.txt':k for k in PASTES})
    links.update({'n64man/os/osVoice'+k+'.html':'osVoice'+k for k in FUNCTIONS})
    items = [f'<a href="sources/{k}">{v}</a>' for k,v in links.items() if (CACHE/'sources'/k).exists()]
    return '<h2>Local originals</h2><div class="links">'+' '.join(items)+'</div>'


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
