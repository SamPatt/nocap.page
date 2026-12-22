#!/usr/bin/env python3
"""NO-CAP entry tool. Standard library only, so any agent or CI runner can use it.

  python3 nocap.py new  entry.json    fill in "id" (and "filed" if missing), print the box to paste into the post
  python3 nocap.py box  entry.json    print the box again
  python3 nocap.py check entry.json [--no-fetch]   validate; confirm the id appears on the author's page
  python3 nocap.py index entries/ out.json         collect all entries for the site

An entry's id is a hash of the author's name and their predictions. The author puts the id in the
original post (the "box"), so the post itself shows the author filed exactly these predictions.
Changing any prediction changes the id.
"""
import datetime, hashlib, json, re, sys, urllib.request
from pathlib import Path

SITE = 'https://nocap.page'
PRED_KEYS = {'prediction', 'check_date', 'source', 'confidence'}
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def entry_id(e):
    core = {'author': e['author'], 'predictions': e['predictions']}
    blob = json.dumps(core, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return 'nc-' + hashlib.sha256(blob).hexdigest()[:12]


def problems(e):
    out = []
    if e.get('nocap') != '0.1': out.append('"nocap" must be "0.1"')
    if not isinstance(e.get('author'), str) or not e['author'].strip(): out.append('"author" is required')
    w = e.get('work')
    if not isinstance(w, dict) or not str(w.get('url', '')).startswith('https://'): out.append('"work.url" must be an https link to the original piece')
    elif not w.get('title'): out.append('"work.title" is required')
    ps = e.get('predictions')
    if not isinstance(ps, list) or not ps: out.append('"predictions" needs at least one prediction')
    else:
        for i, p in enumerate(ps, 1):
            if not isinstance(p, dict): out.append(f'prediction {i} must be an object'); continue
            extra = set(p) - PRED_KEYS
            if extra: out.append(f'prediction {i}: unknown fields {sorted(extra)}')
            if not str(p.get('prediction', '')).strip(): out.append(f'prediction {i}: "prediction" is required')
            if not str(p.get('source', '')).strip(): out.append(f'prediction {i}: "source" (where the answer will come from) is required')
            if not DATE.match(str(p.get('check_date', ''))): out.append(f'prediction {i}: "check_date" must be YYYY-MM-DD')
            c = p.get('confidence')
            if c is not None and not (isinstance(c, (int, float)) and 0 < c < 1): out.append(f'prediction {i}: "confidence" must be between 0 and 1, or left out')
    if not DATE.match(str(e.get('filed', ''))): out.append('"filed" must be YYYY-MM-DD')
    if not out and e.get('id') != entry_id(e): out.append(f'"id" should be {entry_id(e)} (it is a hash of author + predictions)')
    return out


def box(e):
    n = len(e['predictions']); link = f"{SITE}/registry/#{e['id']}"
    noun = 'prediction' if n == 1 else 'predictions'
    text = f"NO-CAP: this piece makes {n} falsifiable {noun}, filed to be checked. {link} ({e['id']})"
    html = (f'<p style="border:1px solid #c9d2dd;border-left:4px solid #0b5cad;border-radius:6px;padding:10px 14px;font:15px/1.45 system-ui,sans-serif">'
            f'<b>NO-CAP</b> · This piece makes {n} falsifiable {noun}, filed to be checked. '
            f'<a href="{link}">See the entry</a> <code>{e["id"]}</code></p>')
    md = f"**NO-CAP** · This piece makes {n} falsifiable {noun}, filed to be checked. [See the entry]({link}) `{e['id']}`"
    return text, html, md


def page_has_id(url, i):
    req = urllib.request.Request(url, headers={'User-Agent': 'nocap-check/0.1'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return i in r.read(3_000_000).decode('utf-8', 'replace')


def main(a):
    if len(a) < 2: print(__doc__); return 2
    cmd, path = a[0], Path(a[1])
    if cmd == 'index':
        es = sorted((json.loads(f.read_text()) for f in path.glob('nc-*.json')), key=lambda e: e['filed'])
        Path(a[2]).write_text(json.dumps(es, ensure_ascii=False, indent=1)); print(len(es), 'entries'); return 0
    e = json.loads(path.read_text())
    if cmd == 'new':
        e.setdefault('filed', datetime.date.today().isoformat())
        e = {'nocap': '0.1', 'id': None, **{k: v for k, v in e.items() if k not in ('nocap', 'id')}}
        draft = not str((e.get('work') or {}).get('url', ''))
        bad = [p for p in problems({**e, 'id': 'x'}) if '"id"' not in p and not (draft and '"work.url"' in p)]
        if bad: print('Fix first:\n- ' + '\n- '.join(bad)); return 1
        e['id'] = entry_id(e); path.write_text(json.dumps(e, ensure_ascii=False, indent=2) + '\n'); cmd = 'box'
        print('id:', e['id'], '\n')
        if draft: print('Draft: add "work.url" once the piece is published, then run check before filing.\n')
    if cmd == 'box':
        t, h, m = box(e); print('Plain text:\n' + t + '\n\nHTML:\n' + h + '\n\nMarkdown:\n' + m); return 0
    if cmd == 'check':
        bad = problems(e)
        if path.name != f"{e.get('id')}.json": bad.append(f'file should be named {e.get("id")}.json')
        if bad: print('NOT VALID\n- ' + '\n- '.join(bad)); return 1
        print('valid:', e['id'])
        if '--no-fetch' in a: return 0
        try: ok = page_has_id(e['work']['url'], e['id'])
        except Exception as x: print('proof: could not fetch the page:', x); return 1
        print('proof:', 'found the id on the author\'s page' if ok else 'id NOT found on the author\'s page yet'); return 0 if ok else 1
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
