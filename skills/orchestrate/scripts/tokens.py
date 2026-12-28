#!/usr/bin/env python3
"""Tokens and cost of an /orchestrate job. Reads only this session's own usage numbers, sends nothing anywhere.

  tokens.py plan  --session ID --read FILES... --lines N [--fixes N] [--questions N] [--hunts N] [--tune N] [--pages N]
      Before the job: an ESTIMATE for Opus alone and for the team, and whether the job is big enough.
  tokens.py count LEAD_ID... --session ID [--wasted ID...]
      After the job: what the team really used (COUNTED), next to an estimate for Opus alone. That one is made from the
      team's own steps: without briefs, reports and what was read twice, replayed as one Opus conversation.

  --read       files or folders the job really has to read (not the whole project)
  --lines      new or changed lines, roughly
  --fixes      bugs to find and fix
  --questions  questions one look at the data or code can answer
  --hunts      questions that need experiments of their own ("can somebody cheat here, with numbers")
  --tune       goals you only reach by changing something, running it and looking again
  --pages      pages or screens that have to be opened and looked at
  --wasted     only for count: helpers whose work was thrown away and done again by somebody else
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


TALK = {'Agent', 'Task', 'SendMessage', 'SubagentHandback'}


def steps(path):
    """Every reply of a helper with what it wrote, what came in after it, and how much of it was talk between agents."""
    seen, owner = collections.OrderedDict(), {}
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            try:
                x = json.loads(line)
            except ValueError:
                continue
            m = x.get('message') or {}
            c = m.get('content')
            if not isinstance(c, list):
                c = []
            if x.get('type') == 'assistant' and m.get('usage') and '<' not in (m.get('model') or ''):
                s = seen.setdefault(m.get('id'), {'model': m.get('model'), 'start': stamp(x.get('timestamp')), 'talk': 0, 'all': 0, 'other': 0, 'got': []})
                s['usage'], s['end'] = m['usage'], stamp(x.get('timestamp'))
                for b in c:
                    if b.get('type') == 'tool_use':
                        owner[b.get('id')], n = m.get('id'), len(json.dumps(b.get('input')))
                        s['all'] += n
                        if b.get('name') in TALK:
                            s['talk'] += n
                        else:
                            s['other'] += 1
                    elif b.get('type') == 'text':
                        s['all'] += len(b.get('text') or '')
            elif x.get('type') == 'user':
                for b in c:
                    if b.get('type') == 'tool_result' and b.get('tool_use_id') in owner:
                        y = b.get('content')
                        s = seen[owner[b['tool_use_id']]]
                        s['got'].append(y if isinstance(y, str) else '\n'.join(z.get('text') or '' for z in y or [] if isinstance(z, dict)))
    out = list(seen.values())
    for i, s in enumerate(out):
        w, _, r, o, n = parts(s['usage'])
        s['full'], s['wrote'], s['stored'] = w + r + n, o, w
    for i, s in enumerate(out):
        s['came'] = max(0, out[i + 1]['full'] - s['full'] - s['wrote']) if i + 1 < len(out) else 0
        s['again'] = max(0, s['stored'] - max(0, s['full'] - out[i - 1]['full'])) if i else 0  # stored a second time
        s['wait'] = s['start'] - out[i - 1]['end'] if i else 0
    return out


# What Opus would have needed of what a helper read and wrote: low, middle, high. With ten helpers side by side, some
# doing the same job twice, much of it is only there because it's cheap. Checked on nine practice runs with version 2 whose
# price with Opus alone is known: on average right, a single job off by up to about a third.
LABOR = ({'opus': 1, 'sonnet': .7, 'haiku': .08}, {'opus': 1, 'sonnet': 1, 'haiku': .15}, {'opus': 1, 'sonnet': 1.3, 'haiku': .25})
WANDER = 25  # a helper that takes more steps than this has lost its way, and Opus wouldn't have paid for that
FULL, SHORT = 364000, 133000  # where a conversation gets shortened, and what is left of it


def replay(files, start, store, wasted):
    """What the team's work would have cost as one Opus conversation that begins at start: [(tokens, dollars)] for LABOR."""
    p, team, first = PRICE['opus'], [(f, steps(f)) for f in files if not any(w in os.path.basename(f) for w in wasted)], {}
    for s, f in sorted(((s, f) for f, ss in team for s in ss), key=lambda x: x[0]['start']):
        twice = every = 0
        for line in (l.strip() for g in s['got'] for l in g.split('\n')):
            if len(line) >= 30:
                every += len(line)
                twice += len(line) if first.setdefault(line, f) != f else 0
        s['new'] = 1 - twice / every if every else 1
    out = []
    for share in LABOR:
        ctx, new, tokens, dollars = start, 0, 0, 0
        for f, ss in team:
            k = share[kind(ss[0]['model'])] if ss else 1
            if k != 1 or ss and kind(ss[0]['model']) != 'opus':
                k *= min(1, WANDER / max(1, len(ss)))
            read = write = due = 0
            for i, s in enumerate(ss):
                last = i == len(ss) - 1
                if not s['talk'] or s['other']:  # a step that only talks to the others is left out
                    talk = s['talk'] / max(1, s['all'])
                    write += k * s['wrote'] * (1 - talk)
                    came = min(s['came'], sum(map(len, s['got'])) / 3.3) if s['talk'] else s['came']
                    read += k * came * s['new']
                    due += k
                if due >= 1 or last and read + write:
                    if ctx + new > FULL:
                        dollars += (SHORT - 20000) * store / 1e6
                        ctx, new = SHORT, 0
                    dollars += (ctx * p[2] + new * store + write * p[3]) / 1e6
                    tokens += ctx + new + write
                    ctx, new, read, write, due = ctx + new, read + write, 0, 0, max(0, due - 1)
        out.append((tokens, dollars))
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
    files = 1.3 * chars / 3.3
    files = min(files, 100000) + .6 * max(0, files - 100000)  # with many files, nobody reads all of every one
    read = 13000 + files + 4500 * a.fixes + 9000 * a.questions
    write = 2.5 * a.lines * wide / 3.3 + 2500 * a.fixes + 3500 * a.questions
    hard = a.hunts ** .5
    return read, write, HARD_READ * hard, HARD_WRITE * hard


HARD_READ, HARD_WRITE = 185000, 40000
# Dollars for Opus alone per goal to tune and per page to look at, and what a team pays of that. One real job each, so rough.
TUNE, PAGE, TUNE_TEAM, PAGE_TEAM = 4.9, .8, .95, .75


def run_of(ctx, steps, read, write, store):
    """Tokens and dollars of an Opus that starts at ctx (already stored) and reads and writes this much."""
    p, mid = PRICE['opus'], ctx + (read + write) / 2
    return steps * mid + write, ((read + write) * store + write * p[3] + steps * mid * p[2]) / 1e6


def alone(job, start, store):
    r, w = job[0] + job[2], job[1] + job[3]
    return run_of(start, 3 + (r + w) / 12000, r, w, store)


def team(job, start, store):
    """Four steps here, a lead with an empty conversation that thinks, does the hard part and checks, and Haiku helpers
    that do all the labor at once, some of it twice. Fitted to the practice jobs done with version 2."""
    r, w, hr, hw = job
    lead = run_of(0, 7 + 12 * hr / HARD_READ, 36000 + .35 * w + LEAD_READ * hr, 5000 + .27 * w + LEAD_WRITE * hw, PRICE['opus'][0])
    main = run_of(start, 4, 5000, 2500, store)
    helpers = HELP + HELP_READ * r / 1e6 + HELP_WRITE * w / 1e6
    return main[0] + lead[0], main[1] + lead[1] + helpers


LEAD_READ, LEAD_WRITE = .45, .45  # what the lead still needs of a hard question, after Haiku has prepared it
HELP, HELP_READ, HELP_WRITE = .04, .7, 6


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
    for k in ('lines', 'fixes', 'questions', 'hunts', 'tune', 'pages'):
        q.add_argument('--' + k, type=int, default=0)
    q.add_argument('--wasted', nargs='*', default=[])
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
    here = sum(parts(now[0][1])[k] for k in (0, 2, 4)) if now else 0
    job = size_job(a)
    at, ad = alone(job, start, store)
    extra = TUNE * a.tune + PAGE * a.pages
    at, ad = at * (1 + extra / ad), ad + extra

    if a.what == 'plan':
        tt, td = team(job, start, store)
        td = max(td, .35 * (ad - extra))  # never promise more than was measured
        more = TUNE_TEAM * TUNE * a.tune + PAGE_TEAM * PAGE * a.pages
        tt, td = tt * (1 + more / td), td + more
        save = 1 - td / ad
        print('ESTIMATE (can be off by about a third either way)')
        print(f'Opus alone: about {short(at)} Opus tokens, ${ad:.2f}')
        print(f'Team:       about {short(tt)} Opus tokens, ${td:.2f} with the helpers')
        if start > 110000:
            print(f'long conversation: this one holds {short(start)} tokens. In a new session the job would cost up to ${(start - FRESH) * (store + 1) / 1e6:.2f} less.')
        if a.tune and save < .25:
            print(f'saves little: about {max(0, save):.0%}. Tuning is one step after the other, so there is little to share out. In mode 1, do it alone and let a Haiku helper do the long runs.')
        elif ad - td < .25 or save < .25:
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
    all_steps = [s for f in files for s in steps(f)]
    again = sum(cost(s['model'], {'cache_creation_input_tokens': s['again'], 'cache_creation': {'ephemeral_1h_input_tokens':
                s['again'] if parts(s['usage'])[1] else 0}}) for s in all_steps if s['wait'] > 290 and s['again'] > 5000)
    if again > .05:
        print(f'  Of that ${again:.2f} for storing things again after long breaks')
    (_, low), (tokens, middle), (_, high) = replay(files, min(start, FRESH), store, a.wasted)  # a long conversation isn't the team's merit
    print(f'ESTIMATE for Opus alone, from the work the team did: {short(tokens)} Opus tokens, ${middle:.2f} (rough, between ${low:.2f} and ${high:.2f})')
    if dollars < middle:
        print(f'SAVED: probably {max(0, 1 - dollars / low):.0%} to {1 - dollars / middle:.0%} of the cost. Say the lower number: in practice this estimate was too high as often as too low.')
    else:
        print('SAVED: nothing. Opus alone would have been about as cheap or cheaper.')
    if here > 180000:  # a new session starts at about 85,000, so earlier isn't worth it
        print(f'long conversation: this one holds {short(here)} tokens, and every step reads them again. Go on in a new session.')


if __name__ == '__main__':
    main()
