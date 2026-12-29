#!/usr/bin/env python3
"""Checks the game entries and builds the members part of the Candyland Labs page. Python only, nothing to install.

  games.py check GAMES                                   say what is wrong with the entries, if anything
  games.py build GAMES TEMPLATE OUT                      write OUT/index.html and OUT/members/
  games.py sync REMOTE TEMPLATE OUT STATE                fetch main from REMOTE, and build when something changed
"""
import hashlib, html, json, os, re, struct, subprocess, sys, tempfile, unicodedata
from pathlib import Path
from urllib.parse import urlsplit

STATUS = {'Playable': 'play', 'In testing': 'test', 'In development': 'dev'}
LENGTH = {'name': (2, 40), 'maker': (2, 32), 'description': (20, 200), 'link': (12, 200), 'status': (1, 20)}
PICTURES = ('picture.png', 'picture.jpg', 'picture.webp')
START, END = '<!-- member games: start -->', '<!-- member games: end -->'
EMPTY = ('<p class="empty">No member games here yet. Made a game? Share it in #gaming-chat on the Candyland Discord '
         "and we'll add it to this page.</p>")


def picture_size(data, kind):
    """Width and height, or None when the file is not really that kind of picture."""
    try:
        if kind == '.png' and data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:16] == b'IHDR':
            return struct.unpack('>II', data[16:24])
        if kind == '.webp' and data[:4] == b'RIFF' and data[8:12] == b'WEBP':
            if data[12:16] == b'VP8X':
                return 1 + int.from_bytes(data[24:27], 'little'), 1 + int.from_bytes(data[27:30], 'little')
            if data[12:16] == b'VP8L':
                bits = int.from_bytes(data[21:25], 'little')
                return 1 + (bits & 0x3fff), 1 + (bits >> 14 & 0x3fff)
            if data[12:16] == b'VP8 ':
                width, height = struct.unpack('<HH', data[26:30])
                return width & 0x3fff, height & 0x3fff
        if kind == '.jpg' and data[:3] == b'\xff\xd8\xff':
            at = 2
            while data[at] == 0xff:
                mark, size = data[at + 1], struct.unpack('>H', data[at + 2:at + 4])[0]
                if 0xc0 <= mark <= 0xcf and mark not in (0xc4, 0xc8, 0xcc):
                    height, width = struct.unpack('>HH', data[at + 5:at + 9])
                    return width, height
                at += 2 + size
    except (IndexError, struct.error):
        pass
    return None


def read_entry(folder):
    """One entry as (entry, problems)."""
    bad = []
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', folder.name) or len(folder.name) > 40:
        bad.append('the folder name may only have small letters, numbers and single dashes, up to 40 characters')
    files = sorted(folder.iterdir())
    if any(f.is_symlink() or not f.is_file() for f in files):
        return None, bad + ['the folder may only contain normal files']
    names = [f.name for f in files]
    pictures = [n for n in names if n in PICTURES]
    if 'game.json' not in names:
        return None, bad + ['game.json is missing']
    if len(pictures) != 1:
        bad.append('there must be exactly one picture: picture.png, picture.jpg or picture.webp')
    extra = [n for n in names if n != 'game.json' and n not in PICTURES]
    if extra:
        bad.append('these files do not belong here: ' + ', '.join(extra))
    try:
        small = (folder / 'game.json').stat().st_size <= 4096
        entry = json.loads((folder / 'game.json').read_text('utf-8')) if small else None
    except (ValueError, RecursionError):
        entry = None
    if not isinstance(entry, dict):
        return None, bad + ['game.json is not valid. Check the quotes and commas']
    if set(entry) != set(LENGTH):
        return None, bad + ['game.json must have exactly these fields: ' + ', '.join(LENGTH)]
    for field, (low, high) in LENGTH.items():
        value = entry[field]
        if not isinstance(value, str) or value != value.strip() or not low <= len(value) <= high:
            bad.append(f'{field} must be text of {low} to {high} characters, without spaces around it')
        elif any(unicodedata.category(c) in ('Cc', 'Cf', 'Co', 'Cs', 'Zl', 'Zp') and c != '\u200d' for c in value):
            bad.append(f'{field} has a hidden character in it')
    if bad:
        return None, bad
    if entry['status'] not in STATUS:
        bad.append('status must be one of: ' + ', '.join(STATUS))
    try:
        link = urlsplit(entry['link'])
        good = (link.scheme == 'https' and link.username is None and link.port is None
                and re.fullmatch(r'([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}', link.hostname or '')
                and re.fullmatch(r'[!-~]+', entry['link']) and not re.search(r'["\'<>\\`]', entry['link']))
    except ValueError:
        good = False
    if not good:
        bad.append('link must be a normal web address that starts with https://')
    picture = folder / pictures[0]
    if picture.stat().st_size > 1_000_000:
        return None, bad + ['the picture is bigger than 1 MB']
    data = picture.read_bytes()
    size = picture_size(data, picture.suffix)
    if size is None:
        bad.append(f'{picture.name} is not a real {picture.suffix[1:]} picture')
    elif not all(192 <= side <= 4096 for side in size):
        bad.append('the picture must be 192 to 4096 pixels wide and high')
    if b'Exif\0\0' in data or b'eXIf' in data or (picture.suffix == '.webp' and b'EXIF' in data):
        bad.append('the picture still has camera details in it, which can show where it was taken. Use a screenshot instead')
    entry.update(slug=folder.name, data=data, file=f'{folder.name}-{hashlib.sha256(data).hexdigest()[:10]}{picture.suffix}')
    return entry, bad


def read_all(games):
    entries, problems, seen = [], [], {}
    if Path(games).is_symlink() or not Path(games).is_dir():
        return [], ['the games folder is missing']
    for folder in sorted(Path(games).iterdir()):
        if folder.name == 'README.md' and folder.is_file() and not folder.is_symlink():
            continue
        if folder.is_symlink() or not folder.is_dir():
            problems.append(f'{folder.name}: only game folders belong in games/')
            continue
        entry, bad = read_entry(folder)
        problems += [f'{folder.name}: {line}' for line in bad]
        if entry and not bad:
            key = entry['name'].casefold()
            if key in seen:
                problems.append(f'{folder.name}: {seen[key]} already uses that name')
            seen[key] = folder.name
            entries.append(entry)
    return sorted(entries, key=lambda e: e['name'].casefold()), problems


def card(e):
    t = {k: html.escape(e[k], quote=True) for k in ('name', 'maker', 'description', 'link', 'status', 'file')}
    return (f'<article class="game">\n  <img class="icon shot" src="members/{t["file"]}" alt="" width="96" height="96" loading="lazy">\n'
            f'  <div><h3><a href="{t["link"]}" rel="nofollow ugc noopener">{t["name"]}</a></h3><p>{t["description"]}</p>'
            f'<ul class="facts"><li>Made by {t["maker"]}</li></ul></div>\n'
            f'  <span class="status s-{STATUS[e["status"]]}">{t["status"]}</span>\n</article>')


def replace(path, data):
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.new-')
    with os.fdopen(fd, 'wb') as f:
        f.write(data)
    os.chmod(temp, 0o644)
    os.replace(temp, path)


def build(games, template, out):
    """Pictures first, then the page, then old pictures. A problem anywhere leaves the page as it was."""
    entries, problems = read_all(games)
    if problems:
        raise SystemExit('Not built:\n' + '\n'.join(problems))
    page = Path(template).read_text('utf-8')
    if page.count(START) != 1 or page.count(END) != 1:
        raise SystemExit('Not built: the page template has no place for member games')
    head, rest = page.split(START)
    page = head + START + '\n' + ('\n'.join(map(card, entries)) or EMPTY) + '\n' + END + rest.split(END)[1]
    members = Path(out) / 'members'
    members.mkdir(mode=0o755, exist_ok=True)
    for e in entries:
        if not (members / e['file']).exists():
            replace(members / e['file'], e['data'])
    replace(Path(out) / 'index.html', page.encode())
    for old in members.iterdir():
        if old.name not in {e['file'] for e in entries} and re.fullmatch(r'[a-z0-9-]+-[0-9a-f]{10}\.(png|jpg|webp)', old.name):
            old.unlink()
    return len(entries)


def sync(remote, template, out, state):
    state = Path(state)
    git = lambda *a: subprocess.run(['git', '-c', 'core.symlinks=false', '-C', str(state / 'repo'), *a], check=True,
                                    capture_output=True, text=True, timeout=60).stdout.strip()
    if not (state / 'repo').exists():
        subprocess.run(['git', 'init', '-q', '--bare', str(state / 'repo')], check=True)
    git('fetch', '-q', '--depth=1', '--no-tags', remote, '+refs/heads/main:refs/heads/main')
    commit = git('rev-parse', 'refs/heads/main')
    want = commit + ' ' + hashlib.sha256(Path(template).read_bytes() + Path(__file__).read_bytes()).hexdigest()[:16]
    done = state / 'built'
    if done.exists() and done.read_text() == want:
        return
    with tempfile.TemporaryDirectory(dir=state) as folder:
        git(f'--work-tree={folder}', 'checkout', '-q', '-f', 'refs/heads/main', '--', 'games')
        count = build(Path(folder) / 'games', template, out)
    replace(done, want.encode())
    print(f'built from {commit[:10]}: {count} member games', flush=True)


if __name__ == '__main__':
    what, args = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if what == 'check' and len(args) == 1:
        found, wrong = read_all(args[0])
        print('\n'.join(wrong) if wrong else f'{len(found)} entries, all good')
        sys.exit(bool(wrong))
    elif what == 'build' and len(args) == 3:
        print(build(*args), 'member games')
    elif what == 'sync' and len(args) == 4:
        sync(*args)
    else:
        sys.exit(__doc__)
