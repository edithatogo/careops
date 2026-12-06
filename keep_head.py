import re, sys

def keep_head(path):
    with open(path, 'r') as f:
        text = f.read()
    pattern = re.compile(
        r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> origin/main\n',
        re.M | re.S,
    )
    text, n = pattern.subn(lambda m: m.group(1), text)
    with open(path, 'w') as f:
        f.write(text)
    print(f"{path}: resolved {n} conflict blocks (kept HEAD)")
    return n

if __name__ == '__main__':
    total = 0
    for p in sys.argv[1:]:
        total += keep_head(p)
    print(f"TOTAL: {total} blocks resolved")
