#!/usr/bin/env python3
"""Do the tests notice mistakes? Puts one mistake at a time into a copy of the project and runs the tests there.

  python3 breaks.py FOLDER "TEST COMMAND" <<'E'
  src/price.js ||| HIGH=1.75 ||| HIGH=2.1
  src/price.js ||| if(n>0) ||| if(n>=0)
  E

One mistake per line: file ||| text as it is now ||| text with the mistake. The first place that matches gets changed
(\\n stands for a line break). The project itself is never touched. A test run that hangs counts as noticed.

  python3 breaks.py FOLDER "TEST COMMAND" --auto src/price.js [src/week.js ...] [--count 40] [--seed 1]

Makes the mistakes itself, by chance: numbers, comparisons, and/or, plus/minus, true/false, min/max. Another seed gives
other mistakes. Shows line and place of every one the tests didn't notice.
  --limit SECONDS   per test run (without it: eight times what the tests normally need, at least 10)
  --seconds N       stop after this long and count what was tried until then (90)
  --jobs N          at the same time (4). All runs of this script on a computer together never take more than
                    two thirds of its cores, so many helpers can use it side by side.
"""
import argparse, concurrent.futures, contextlib, os, random, re, shutil, signal, subprocess, sys, tempfile, time

try:
    import fcntl
except ImportError:  # Windows: no sharing between several runs, only --jobs
    fcntl = None

SKIP = shutil.ignore_patterns('.git', '__pycache__', '.venv', 'venv', 'dist', 'build')


@contextlib.contextmanager
def slot():
    """Waits until one of the places for test runs on this computer is free."""
    if not fcntl:
        yield
        return
    folder = os.path.join(tempfile.gettempdir(), f'breaks-slots-{os.getuid()}')
    os.makedirs(folder, exist_ok=True)
    places = list(range(max(2, (os.cpu_count() or 4) * 2 // 3)))
    while True:
        random.shuffle(places)
        for i in places:
            f = open(os.path.join(folder, str(i)), 'w')
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close()
                continue
            try:
                yield
            finally:
                f.close()
            return
        time.sleep(.1)


def run(folder, command, limit):
    """True when the tests pass."""
    with slot():
        return run_now(folder, command, limit)


def run_now(folder, command, limit):
    p = subprocess.Popen(command, shell=True, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        out = p.communicate(timeout=limit)[0]
        return p.returncode == 0, out.decode(errors='replace')[-600:]
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return False, f'still running after {limit:.0f} seconds'


SWAP = {'<': '>=', '>': '<=', '<=': '>', '>=': '<', '===': '!==', '!==': '===', '==': '!=', '!=': '==', '&&': '||', '||': '&&', ' and ': ' or ',
        ' or ': ' and ', '+': '-', '-': '+', 'true': 'false', 'false': 'true', 'True': 'False', 'False': 'True', 'Math.min': 'Math.max',
        'Math.max': 'Math.min', 'min(': 'max(', 'max(': 'min('}
# strings and comments first, so nothing in them gets changed
PLACES = re.compile(r"""(?P<skip>'''.*?'''|\"\"\".*?\"\"\"|'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`|/\*.*?\*/|(?<![:\\])//[^\n]*|HASH[^\n]*)
    |(?P<word>\b(?:true|false|True|False|Math\.min|Math\.max)\b|(?<![\w.])(?:min|max)\(|[ ](?:and|or)[ ])
    |(?P<sign>===|!==|==|!=|<=|>=|&&|\|\||(?<![=<>-])[<>](?![<>=])|(?<=[\w)\]])\s*[+-](?![+\-=>])(?=\s*[\w(.]))
    |(?P<num>(?<![\w.$#])(?:\d+\.?\d*|\.\d+)(?![\w.]))""", re.S | re.X)


def by_chance(root, files, count, seed):
    """[file, from, to, new text] for mistakes at random places."""
    luck, all_places = random.Random(seed), []
    for name in files:
        text = open(os.path.join(root, name), encoding='utf-8').read()
        places = re.compile(PLACES.pattern.replace('HASH', '[#]' if name.endswith(('.py', '.rb', '.sh')) else '(?!)'), PLACES.flags)
        for m in places.finditer(text):
            old = m.group()
            if m.group('skip') is not None:
                continue
            if m.group('num') is not None:
                v = float(old)
                new = '1' if v == 0 else '%g' % (v + max(1, round(v * .4))) if '.' not in old else '%g' % (v * 1.4)
            else:
                new = old.replace(old.strip(), SWAP[old.strip()]) if old.strip() in SWAP else SWAP[old]
            all_places.append([name, m.start(), m.end(), new])
    luck.shuffle(all_places)
    return all_places[:count]


def loads(path):
    """False when the mistake broke the file itself. That would be noticed by everybody and says nothing."""
    try:
        if path.endswith('.py'):
            compile(open(path, encoding='utf-8').read(), path, 'exec')
        elif path.endswith(('.js', '.cjs', '.mjs')) and shutil.which('node'):
            return subprocess.run(['node', '--check', path], capture_output=True, timeout=30).returncode == 0
    except (SyntaxError, ValueError):
        return False
    except subprocess.TimeoutExpired:
        pass
    return True


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('folder')
    q.add_argument('command')
    q.add_argument('--limit', type=float, default=0)
    q.add_argument('--jobs', type=int, default=4)
    q.add_argument('--seconds', type=float, default=90)
    q.add_argument('--auto', nargs='+', default=[])
    q.add_argument('--count', type=int, default=40)
    q.add_argument('--seed', type=int, default=1)
    a = q.parse_args()
    root = os.path.abspath(a.folder)
    for name in a.auto:
        if not os.path.isfile(os.path.join(root, name)):
            sys.exit(f'not found in {root}: {name}')
    todo = by_chance(root, a.auto, a.count, a.seed)
    for line in [] if a.auto else sys.stdin.read().splitlines():
        if line.strip():
            part = [x.strip().replace('\\n', '\n') for x in line.split('|||')]
            if len(part) != 3 or not part[1]:
                sys.exit(f'not "file ||| now ||| mistake": {line[:120]}')
            todo.append(part)
    if not todo:
        sys.exit('no mistakes given')
    top = tempfile.mkdtemp(prefix='breaks-')

    over = time.time() + a.seconds

    def one(i):
        if i >= 0 and time.time() > over:
            return 'late', ''
        folder = os.path.join(top, str(i), os.path.basename(root) or 'p')
        shutil.copytree(root, folder, ignore=lambda d, n: set(SKIP(d, n)) | ({'node_modules'} & set(n)), symlinks=True)
        if os.path.isdir(os.path.join(root, 'node_modules')):
            os.symlink(os.path.join(root, 'node_modules'), os.path.join(folder, 'node_modules'))
        try:
            if i < 0:
                return run(folder, a.command, a.limit)
            if a.auto:
                name, start, end, new = todo[i]
                path = os.path.join(folder, name)
                text = open(path, encoding='utf-8').read()
                open(path, 'w', encoding='utf-8').write(text[:start] + new + text[end:])
                return run(folder, a.command, a.limit) if loads(path) else (None, '')
            name, now, wrong = todo[i]
            path = os.path.join(folder, name)
            text = open(path, encoding='utf-8').read() if os.path.isfile(path) else ''
            if now not in text or now == wrong:
                return None, ''
            open(path, 'w', encoding='utf-8').write(text.replace(now, wrong, 1))
            return run(folder, a.command, a.limit)
        finally:
            shutil.rmtree(os.path.join(top, str(i)), ignore_errors=True)

    try:
        given, a.limit = a.limit, a.limit or 120
        begin = time.time()
        good, out = one(-1)
        a.limit = given or max(10, 8 * (time.time() - begin))
        if not good:
            sys.exit(f'THE TESTS FAIL WITHOUT ANY MISTAKE, so this says nothing:\n{out}')
        with concurrent.futures.ThreadPoolExecutor(max(1, a.jobs)) as pool:
            result = [r[0] for r in pool.map(one, range(len(todo)))]
    finally:
        shutil.rmtree(top, ignore_errors=True)
    late = result.count('late')
    print(f'noticed {result.count(False)} of {len(result) - result.count(None) - late}' + (f' (seed {a.seed})' if a.auto else '') +
          (f', {late} more not tried, because {a.seconds:.0f} seconds were over' if late else ''))
    if a.auto:
        for r, (name, start, end, new) in sorted(zip(result, todo), key=lambda x: x[1][:2]):
            if r is True:
                text = open(os.path.join(root, name), encoding='utf-8').read()
                line = text.count('\n', 0, start) + 1
                before, after = text[max(0, start - 45):start].split('\n')[-1], text[end:end + 30].split('\n')[0]
                print(f'NOT NOTICED {name}:{line}  {before}[{text[start:end].strip()} -> {new.strip()}]{after}')
        return
    for r, (name, now, wrong) in zip(result, todo):
        if r is not False and r != 'late':
            print(('NOT NOTICED: ' if r else 'NOT TRIED, text not found: ') + f'{name}: {now[:70]!r} -> {wrong[:70]!r}')


if __name__ == '__main__':
    main()
