"""Good and bad entries. Run: python3 tools/test_games.py"""
import json, os, struct, sys, tempfile, zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import games

GOOD = {'name': 'Gumdrop Dash', 'maker': 'Someone', 'description': 'Run, jump and grab every gumdrop.',
        'link': 'https://someone.github.io/gumdrop-dash/', 'status': 'Playable'}


def png(w=200, h=200, extra=b''):
    part = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    rows = b''.join(b'\0' + b'\xd6\x24\x6e' * w for _ in range(h))
    return (b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + extra
            + part(b'IDAT', zlib.compress(rows)) + part(b'IEND', b''))


def problems(change=None, folder='gumdrop-dash', picture=None, name='picture.png', raw=None, extra=None):
    with tempfile.TemporaryDirectory() as top:
        place = Path(top) / folder
        place.mkdir()
        (place / 'game.json').write_text(raw or json.dumps({**GOOD, **(change or {})}))
        (place / name).write_bytes(png() if picture is None else picture)
        if extra:
            extra(place)
        return games.read_all(top)[1]


BAD = {
    'script link': dict(change={'link': 'javascript:alert(1)//aaaa'}), 'http link': dict(change={'link': 'http://example.com/game'}),
    'login in link': dict(change={'link': 'https://user:pw@example.com/'}), 'address link': dict(change={'link': 'https://192.168.1.1/game'}),
    'quote in link': dict(change={'link': 'https://example.com/"onclick='}), 'status': dict(change={'status': 'Done'}),
    'long text': dict(change={'description': 'x' * 201}), 'hidden character': dict(change={'name': 'Gum\u202edrop'}),
    'extra field': dict(change={'admin': 'yes'}), 'number': dict(change={'name': 5}), 'broken json': dict(raw='{"name": '),
    'folder name': dict(folder='Gumdrop Dash'), 'svg': dict(picture=b'<svg onload="x"/>'), 'tiny picture': dict(picture=png(50, 50)),
    'heavy picture': dict(picture=png() + b'0' * 1_000_000), 'camera details': dict(picture=png(extra=b'\0\0\0\0eXIf\0\0\0\0')),
    'wrong picture name': dict(name='shot.png'), 'extra file': dict(extra=lambda p: (p / 'run.js').write_text('x')),
    'link to another file': dict(extra=lambda p: ((p / 'picture.png').unlink(), os.symlink('/etc/hostname', p / 'picture.png'))),
}
assert problems() == [], problems()
for label, case in BAD.items():
    assert problems(**case), 'accepted: ' + label
with tempfile.TemporaryDirectory() as top:
    place, out = Path(top) / 'games' / 'gumdrop-dash', Path(top) / 'out'
    place.mkdir(parents=True), out.mkdir()
    (place / 'picture.png').write_bytes(png())
    (place / 'game.json').write_text(json.dumps({**GOOD, 'name': '<script>alert(1)</script>', 'maker': '"><b>Me'}))
    (Path(top) / 't.html').write_text(f'<p>before</p>{games.START}{games.END}<p>after</p>')
    assert games.build(place.parent, Path(top) / 't.html', out) == 1
    page = (out / 'index.html').read_text()
    assert '<script>' not in page and '<b>' not in page and page.startswith('<p>before</p>') and page.endswith('<p>after</p>')
    assert len(list((out / 'members').iterdir())) == 1
    (place / 'game.json').write_text('broken')
    try:
        games.build(place.parent, Path(top) / 't.html', out)
        raise AssertionError('built a broken entry')
    except SystemExit:
        assert (out / 'index.html').read_text() == page
print(f'{len(BAD)} bad entries refused, good entry built safely')
