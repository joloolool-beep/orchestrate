#!/usr/bin/env python3
"""Tokens and cost of an /orchestrate job. Reads only this session's own usage numbers, sends nothing anywhere.

  tokens.py plan  --session ID --read FILES... --lines N [--fixes N] [--questions N] [--hunts N]
      Before the job: an ESTIMATE for Opus alone and for the team, and whether the job is big enough.
  tokens.py count LEAD_ID --session ID [the same numbers]
      After the job: what the team really used (COUNTED), next to the estimate for Opus alone.

  --read       files or folders the job really has to read (not the whole project)
  --lines      new or changed lines, roughly
  --fixes      bugs to find and fix
  --questions  questions one look at the data or code can answer
  --hunts      questions that need experiments of their own ("can somebody cheat here, with numbers")
"""
import argparse, collections, glob, json, os, sys, tempfile, time

# List prices, dollars per million tokens, December 2026: cache write 5 min, 1 hour, cache read, output, input
PRICE = {'opus': (5, 8, .2, 20, 4), 'sonnet': (2.5, 4, .1, 10, 2), 'haiku': (.125, .2, .01, .5, .1)}
HAIKU_LONG = (.625, 1, .05, 2.5, .5)  # Haiku, once the conversation is over 100,000 tokens
FRESH = 52000    # what a new session or a general helper starts with
SPREAD = .35     # how far the estimate can be off, either way
SKIP = {'node_modules', '.git', '__pycache__', 'dist', 'build', '.venv', 'venv'}


def kind(model):
    return next((k for k in PRICE if k in (model or '')), 'opus')


def parts(u):
    w, r, i, o = (u.get(k) or 0 for k in ('cache_creation_input_tokens', 'cache_read_input_tokens', 'input_tokens', 'output_tokens'))
    return w, (u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0, r, o, i


def cost(model, u):
    w, h, r, o, i = parts(u)
    p = PRICE[kind(model)]
    if p is PRICE['haiku'] and w + r + i > 100000:
        p = HAIKU_LONG
    return ((w - h) * p[0] + h * p[1] + r * p[2] + o * p[3] + i * p[4]) / 1e6


def replies(path, since=0):
    """One entry per reply (a reply can be spread over several lines): (model, usage)."""
    seen = collections.OrderedDict()
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if '"usage"' not in line:
                continue
            try:
                x = json.loads(line)
            except ValueError:
                continue
            m = x.get('message') or {}
            if x.get('type') != 'assistant' or x.get('isSidechain') and since or not m.get('usage') or '<' in (m.get('model') or ''):
                continue
            if since and stamp(x.get('timestamp')) < since:
                continue
            seen[m.get('id')] = (m.get('model'), m['usage'])
    return list(seen.values())


def stamp(t):
    try:
        import datetime
        return datetime.datetime.fromisoformat((t or '').replace('Z', '+00:00')).timestamp()
    except ValueError:
        return 0


def main_file(session):
    f = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{session}.jsonl')) if session else []
    return f[0] if f else None


def family(session, agent):
    """The transcript of an agent and of everybody it started."""
    hit = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{session or "*"}/subagents/agent-{agent}.jsonl'))
    if not hit:
        return []
    folder = [os.path.dirname(hit[0])]
    kids = collections.defaultdict(list)
    for m in glob.glob(folder[0] + '/agent-*.meta.json'):
        try:
            p = json.load(open(m)).get('parentAgentId')
        except (ValueError, OSError):
            continue
        if p:
            kids[p].append(os.path.basename(m)[6:-10])
    out, todo = [], [agent]
    while todo:
        a = todo.pop()
        f = f'{folder[0]}/agent-{a}.jsonl'
        if os.path.exists(f) and f not in out:
            out.append(f)
            todo += kids[a]
    return out


def text_size(paths):
    chars = code = lines = 0
    for p in paths:
        p = os.path.expanduser(p)
        if not os.path.exists(p):
            sys.exit(f'not found: {p}')
        files = [p] if os.path.isfile(p) else [os.path.join(r, f) for r, d, l in os.walk(p) if not SKIP & set(r.split(os.sep)) for f in l]
        for f in files:
            try:
                if os.path.getsize(f) > 2e6:
                    continue
                t = open(f, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            chars += len(t)
            if not f.endswith(('.md', '.txt', '.json', '.csv', '.log')):
                code += len(t)
                lines += t.count('\n') + 1
    return chars, code / lines if lines else 40  # how wide this project's code is


def size_job(a):
    """What one Opus reads and writes for this job: (labor read, labor written, hard read, hard written).
    Fitted to practice jobs that Opus did alone."""
    chars, wide = text_size(a.read)
    wide = min(110, max(35, wide))
    read = 13000 + 1.3 * chars / 3.3 + 4500 * a.fixes + 9000 * a.questions
    write = 2.5 * a.lines * wide / 3.3 + 2500 * a.fixes + 3500 * a.questions
    hard = a.hunts ** .5
    return read, write, HARD_READ * hard, HARD_WRITE * hard


HARD_READ, HARD_WRITE = 185000, 40000


def run_of(ctx, steps, read, write, store):
    """Tokens and dollars of an Opus that starts at ctx (already stored) and reads and writes this much."""
    p, mid = PRICE['opus'], ctx + (read + write) / 2
    return steps * mid + write, ((read + write) * store + write * p[3] + steps * mid * p[2]) / 1e6


def alone(job, start, store):
    r, w = job[0] + job[2], job[1] + job[3]
    return run_of(start, 3 + (r + w) / 12000, r, w, store)


def team(job, start, store):
    """Four steps here, a light lead with an empty conversation, an Opus specialist for the hard part, helpers for
    the labor. Fitted to the practice jobs done by the team."""
    r, w, hr, hw = job
    short_cache = PRICE['opus'][0]
    ways = [run_of(start, 4, 5000, 2500, store),
            run_of(0, 7, 13300 + 13000 + .24 * r, 5500 + .1 * w, short_cache)]
    if hr:
        ways.append(run_of(0, 12 * (hr / HARD_READ), 11000 + EXPERT_READ * hr, EXPERT_WRITE * hw, short_cache))
    # Past about 20,000 written tokens a job needs Sonnet and second tries more often.
    helpers = .04 + (1.3 * (r + w) + 25 * max(0, w - 20500)) / 1e6
    # With a hard question everybody has more to do, not only the specialist (seen in one practice job).
    main, rest = ways[0][1], sum(x[1] for x in ways[1:]) + helpers
    return sum(x[0] for x in ways), main + rest * (1.25 if hr else 1)


EXPERT_READ, EXPERT_WRITE = .69, .71  # what the specialist needs of that, average of three runs


def short(n):
    return f'{n / 1e6:.1f} million' if n >= 1e6 else f'{round(n / 1000):,},000'


def state_file(session):
    user = os.getuid() if hasattr(os, 'getuid') else 0  # Windows has no getuid
    return os.path.join(tempfile.gettempdir(), f'orchestrate-{user}-{session or "none"}.json')


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('what', choices=['plan', 'count'])
    q.add_argument('agents', nargs='*')
    q.add_argument('--session', default='')
    q.add_argument('--read', nargs='*', default=[])
    for k in ('lines', 'fixes', 'questions', 'hunts'):
        q.add_argument('--' + k, type=int, default=0)
    a = q.parse_args()
    if a.session.startswith('$'):
        a.session = ''
    f = main_file(a.session)
    now = replies(f)[-1:] if f else []
    start = sum(parts(now[0][1])[k] for k in (0, 2, 4)) if now else FRESH
    hour = (now[0][1].get('cache_creation') or {}).get('ephemeral_5m_input_tokens') or 0 if now else 0
    store = PRICE['opus'][0 if hour else 1]  # conversations with the user store for an hour, which costs more
    since = 0
    if a.what == 'plan':
        json.dump({'time': time.time(), 'start': start}, open(state_file(a.session), 'w'))
    else:
        try:
            s = json.load(open(state_file(a.session)))
            since, start = s['time'], s['start']
        except (OSError, ValueError, KeyError):
            pass
    job = size_job(a)
    at, ad = alone(job, start, store)

    if a.what == 'plan':
        tt, td = team(job, start, store)
        save = 1 - td / ad
        print('ESTIMATE (can be off by about a third either way)')
        print(f'Opus alone: about {short(at)} Opus tokens, ${ad:.2f}')
        print(f'Team:       about {short(tt)} Opus tokens, ${td:.2f} with the helpers')
        if ad - td < .25 or save < .25:
            print(f'too small: the team would save {"nothing" if save < .05 else f"only about {save:.0%}"}. In mode 1, do it alone.')
        else:
            if a.hunts:
                print('The hard question stays with Opus, so that part saves little.')
            print(f'worth it: about {save:.0%} cheaper (between {max(0, 1 - td / ad / (1 - SPREAD)):.0%} and {1 - td / ad / (1 + SPREAD):.0%})')
        return

    if not a.agents:
        sys.exit('count needs the agent ids of everybody you started')
    files = list(dict.fromkeys(f for x in a.agents for f in family(a.session, x.strip(','))))
    if not files:
        sys.exit('no usage numbers found for this agent in this session')
    used, dollars = collections.Counter(), 0
    rows = [r for p in files for r in replies(p)] + (replies(f, since) if f and since else [])
    for m, u in rows:
        w, _, r, o, i = parts(u)
        used[kind(m)] += w + r + o + i
        dollars += cost(m, u)
    print('COUNTED: what the team really used' + ('' if f and since else ' (without the steps in the main conversation)'))
    for k in PRICE:
        if used[k]:
            print(f'  {k.capitalize():7}{used[k]:>12,} tokens')
    print(f'  Cost at list prices ${dollars:.2f}')
    print(f'ESTIMATE for Opus alone (can be off by about a third): {short(at)} Opus tokens, ${ad:.2f}')
    save, opus = 1 - dollars / ad, at - used['opus']
    low, high = 1 - dollars / ad / (1 - SPREAD), 1 - dollars / ad / (1 + SPREAD)
    if save > 0:
        print(f'SAVED: about {save:.0%} of the cost (between {max(0, low):.0%} and {high:.0%}), about {short(max(0, opus))} Opus tokens')
    else:
        print('SAVED: nothing. Opus alone would have been about as cheap or cheaper.')


if __name__ == '__main__':
    main()
