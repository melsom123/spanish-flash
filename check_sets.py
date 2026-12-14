"""Check sets.js before pushing a new set:  python check_sets.py

Fails (exit 1) on: a file that doesn't load, a set without key/title/type/date or with a key used twice, a type other
than topic, drill or judge (right-or-wrong cards, shaped [sentence shown, why, what it is meant to say, fix or "", error]), a card not shaped [Spanish, note, English, optional [[Spanish, English], ...], optional [other ways
to say it: 1 or 2 Spanish strings]] (with other ways and no alternative examples, the fourth field is []), a card's Spanish
used twice anywhere (it is the card's identity: history, schedule and voice clip), or a name kept out of practice
material (the map's rule). Prints each set with its card count.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANNED = re.compile(r"\b(kiara|isabella)\b", re.I)


def load():
    js = r'''const window={};eval(require("fs").readFileSync(process.argv[1],"utf8"));process.stdout.write(JSON.stringify(window.SETS_DATA))'''
    r = subprocess.run(["node", "-e", js, str(HERE / "sets.js")], capture_output=True)
    if r.returncode:
        sys.exit("sets.js does not load:\n" + r.stderr.decode("utf-8", "replace"))
    return json.loads(r.stdout.decode("utf-8"))


def main():
    sets, bad, keys, first = load(), [], set(), {}
    for s in sets:
        k = s.get("k")
        where = f"set {k!r}"
        if not k or not s.get("t"):
            bad.append(f"{where}: needs k and t")
        if k in keys:
            bad.append(f"{where}: key used twice")
        keys.add(k)
        if s.get("type") not in ("topic", "drill", "judge"):
            bad.append(f"{where}: type must be topic, drill or judge")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.get("date", "")):
            bad.append(f"{where}: date must be YYYY-MM-DD")
        for c in s.get("c", []):
            if s.get("type") == "judge":
                # a right-or-wrong card: [sentence shown, why, what it is meant to say, the fix or "" when the sentence is right, the error it is about]
                if not (isinstance(c, list) and len(c) == 5 and c[4].strip() and all(isinstance(x, str) for x in c) and all(x.strip() for x in c[:3]) and c[3] != c[0]):
                    bad.append(f"{where}: card not shaped [shown, why, meant, fix or '', error]: {json.dumps(c, ensure_ascii=False)[:80]}")
                    continue
                if c[0] in first:
                    bad.append(f"{where}: {c[0]!r} is already a card in set {first[c[0]]!r}")
                first.setdefault(c[0], k)
                for x in c:
                    if BANNED.search(x):
                        bad.append(f"{where}: a kept-out name in {x!r}")
                continue
            ok = isinstance(c, list) and len(c) in (3, 4, 5) and all(isinstance(x, str) and x.strip() for x in c[:3])
            if ok and len(c) >= 4:
                ok = isinstance(c[3], list) and all(isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v) for v in c[3])
            if ok and len(c) == 5:
                w = c[4]
                ok = isinstance(w, list) and 1 <= len(w) <= 2 and all(isinstance(x, str) and x.strip() for x in w) and len({c[0], *w}) == len(w) + 1
            if not ok:
                bad.append(f"{where}: card not shaped [es, note, en, alts?, ways?]: {json.dumps(c, ensure_ascii=False)[:80]}")
                continue
            texts = [c[0]] + [v[0] for v in (c[3] if len(c) >= 4 else [])] + (c[4] if len(c) == 5 else [])
            if c[0] in first:
                bad.append(f"{where}: {c[0]!r} is already a card in set {first[c[0]]!r}")
            first.setdefault(c[0], k)
            for x in [*texts, c[2]]:
                if BANNED.search(x):
                    bad.append(f"{where}: a kept-out name in {x!r}")
        print(f"{k:12} {s.get('type', '?'):6} {s.get('date', '?'):10} {len(s.get('c', [])):4} cards  {s.get('t')}")
    for b in bad:
        print("  FAIL", b)
    print(f"{len(first)} cards, {'OK' if not bad else f'{len(bad)} problems'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
