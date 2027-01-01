"""Verify the offline VRU archive or optionally fetch a separate comparison cache."""
import argparse
import hashlib
from pathlib import Path
import re
import time
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT/'runtime/vru-reference'
ARCHIVE = ROOT/'docs/vru/archive'
MAN = 'https://ultra64.ca/files/documentation/online-manuals/man/'
JOY = 'https://sites.google.com/site/consoleprotocols/home/nintendo-joy-bus-documentation/n64-specific/voice-recognition-unit'
FUNCTIONS = ('Init ClearDictionary SetWord CheckWord CountSyllables MaskDictionary '
             'StartReadData GetReadData StopReadData ControlGain').split()
PASTES = {
    'ajLzRLze': 'f8cecf3b33d238bdcb0608568d8d53861fb283378014125ab15b744cf9811c36',
    'JWwSVUS7': 'e4cd8506df7ad9b71753e19cbcd6a082c5a6a4a1b072510fa3f7d260b0bc54f8',
    'TcsfwpSM': '6d3cb707ceb6e53d67dff5408185faedb39b3a55699dc4d12858988d962cbaf6',
    '6UiErk5h': '1c7ccf267962a9002201d445d3ce592b662b5d2df34fc0b777a0c2c65475fbce',
    '5Fr9G36N': 'b079fedabee749f3d5ac2ee9152d544c6d04c5d8457a2eea484bd11f121805b8',
    'rNe7CQNf': '9aab247f11bcc2f83ad5269a4630ca415f2fc812f73d71a6a3ed7aa547c809a0',
    'kzMQBeTq': '07a39ce49fe795238d48fca321912d710d8ba8c36f2b8e6246b74d37334537bc',
    'z7qbnviN': 'f4a0987083e8d294934c5965431022f94f3e48d12e3a22f16e93455b83871425',
}


def verify(data, key):
    if hashlib.sha256(data).hexdigest() != PASTES[key]:
        raise ValueError(f'Unexpected source revision for {key}. Check raw bytes and line endings.')


def fetch(path, url, key=None):
    if path.exists():
        data = path.read_bytes()
    else:
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (VRU reference reader)'})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = resp.read()
                break
            except urllib.error.HTTPError as exc:
                if exc.code not in (429, 503) or attempt == 2:
                    raise
                time.sleep(10 * (attempt+1))
    if key:
        verify(data, key)
    if path.suffix == '.gif' and not data.startswith(b'GIF'):
        raise ValueError(url)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def sync(folder, manuals):
    for key in PASTES:
        fetch(folder/(key+'.txt'), 'https://pastebin.com/raw/'+key, key)
    if manuals:
        fetch(folder/'joybus.html', JOY)
        base = 'pro-man/pro26/'
        chapter = fetch(folder/base/'26-08.html', MAN+base+'26-08.html')
        for name in ['index26.8.html','contents26.8.html','top.html']:
            fetch(folder/base/name, MAN+base+name)
        for gif in re.findall(rb'src="\.\./pro26/gif/([\w.-]+\.gif)"', chapter):
            path = base+'gif/'+gif.decode()
            fetch(folder/path, MAN+path)
        for file in ['previous.gif','next.gif']:
            path = 'pro-man/images/'+file
            fetch(folder/path, MAN+path)
        for name in FUNCTIONS:
            path = 'n64man/os/osVoice'+name+'.html'
            fetch(folder/path, MAN+path)


def verify_archive(folder):
    for key in PASTES:
        verify((folder / (key + '.txt')).read_bytes(), key)
    entries = (folder / 'SHA256SUMS').read_text(encoding='utf8').splitlines()
    files = {p.relative_to(folder).as_posix() for p in folder.rglob('*')
             if p.is_file() and p.name not in {'.gitattributes', 'README.md', 'SHA256SUMS'}}
    for line in entries:
        digest, name = line.split('  ', 1)
        if name not in files or hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected or changed archive entry: {name}')
        files.remove(name)
    if files:
        raise ValueError(f'Unlisted archive files: {sorted(files)}')
    return len(entries)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', action='store_true', help='Fetch original responses into a separate cache')
    parser.add_argument('--out', type=Path, help='Destination for --download')
    parser.add_argument('--manuals', action='store_true', help='Include protocol and SDK pages with --download')
    args = parser.parse_args()
    if args.download:
        folder = (args.out or CACHE/'sources').resolve()
        if folder.is_relative_to(ARCHIVE):
            parser.error('Choose a comparison cache outside the checked-in archive.')
        sync(folder, args.manuals)
        print('Verified eight source digests in', folder)
    elif args.out:
        parser.error('--out requires --download')
    else:
        print('Verified', verify_archive(ARCHIVE), 'archive files in', ARCHIVE)
