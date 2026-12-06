import json, sys, re

def load_conflict(path):
    with open(path, 'r') as f:
        text = f.read()
    lines = text.split('\n')
    head_lines, main_lines, tail_lines = [], [], []
    state = 'base'
    for ln in lines:
        if ln.startswith('<<<<<<< HEAD'):
            state = 'head'; continue
        if ln.startswith('======='):
            state = 'main'; continue
        if ln.startswith('>>>>>>> origin/main'):
            state = 'tail'; continue
        if state == 'head':
            head_lines.append(ln)
        elif state == 'main':
            main_lines.append(ln)
        elif state == 'tail':
            tail_lines.append(ln)
    return '\n'.join(head_lines), '\n'.join(main_lines), '\n'.join(tail_lines)

def entries(text):
    text = text.strip().rstrip(',')
    if not text:
        return []
    try:
        return json.loads('[' + text + ']')
    except Exception as e:
        print(f"  parse warn: {e}", file=sys.stderr)
        return []

def resolve(path):
    head_t, main_t, tail_t = load_conflict(path)
    merged = entries(head_t) + entries(main_t)
    # dedup exact
    seen = set(); out = []
    for e in merged:
        k = json.dumps(e, sort_keys=True)
        if k not in seen:
            seen.add(k); out.append(e)
    # Rebuild: everything before head + merged entries + tail
    with open(path, 'r') as f:
        text = f.read()
    lines = text.split('\n')
    before = []
    after = []
    state = 'base'
    for ln in lines:
        if ln.startswith('<<<<<<< HEAD'):
            state = 'head'; continue
        if ln.startswith('======='):
            state = 'main'; continue
        if ln.startswith('>>>>>>> origin/main'):
            state = 'tail'; continue
        if state == 'base' and not head_t:
            before.append(ln)
        elif state == 'tail':
            after.append(ln)
    # Collect 'before' lines up to the head marker
    before_lines = []
    collecting = True
    for ln in lines:
        if ln.startswith('<<<<<<< HEAD'):
            collecting = False
            continue
        if collecting:
            before_lines.append(ln)
    after_lines = []
    collecting_after = False
    for ln in lines:
        if ln.startswith('>>>>>>> origin/main'):
            collecting_after = True
            continue
        if collecting_after:
            after_lines.append(ln)
    # Build new content
    entry_text = ''
    for i, e in enumerate(out):
        comma = ',' if i < len(out) - 1 else ''
        entry_text += json.dumps(e) + comma + '\n'
    new_text = '\n'.join(before_lines).rstrip() + '\n' + entry_text + '\n'.join(after_lines)
    with open(path, 'w') as f:
        f.write(new_text)
    # Validate JSON
    try:
        json.load(open(path))
        print(f"{path}: OK valid JSON, {len(out)} entries")
    except Exception as e:
        print(f"{path}: INVALID JSON: {e}", file=sys.stderr)

if __name__ == '__main__':
    paths = [
        '.careops-security/presidio-reviewed-observatory.json',
        '.careops-security/source-security-reviewed.json',
        'PUBLIC_SOURCE_FILES.json',
    ]
    for p in paths:
        resolve(p)
