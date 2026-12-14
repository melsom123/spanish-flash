"""Turn the Lima voice recordings into the app's clips.

The recordings are made by the map's recorder against this repo's work folder (work/ is not committed):

    pwsh -File C:\\dev\\spanish-fluency-map\\changes\\2026-11-13-card-audio\\record_when_free.ps1 -Work C:\\dev\\spanish-flash\\work

    python make_audio.py todo     work/todo.json: every Spanish text the app can speak (cards and their alternative examples)
    python make_audio.py build    work/rec/<n>.wav -> audio/<key>.mp3, and audio.js (text -> key)
    python make_audio.py retake "<text>" ...   Matt flagged the clip: reject its takes and give it a new file name

A retake marks the text's takes as flagged in work/verdicts.json (the recorder then renders new takes, with new seeds,
from the next take number; run it with -Takes 8) and bumps the text's number in retakes.json, which changes its clip's
file name, so phones fetch the new clip instead of the cached old one.

A text with no passing take has no clip and uses the phone's voice. Keys come from the text, so a reworded card
loses its clip until the next run; old clips stay in audio/ until removed. Recordings derive from OpenSLR 73
(CC BY-SA 4.0, Google) through C:\\dev\\lima-tts, so the clips carry that licence.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
OUT = HERE / "audio"
LEAD = 0.25   # silence before the speech: a phone can swallow the start of playback


RETAKES = HERE / "retakes.json"   # text -> how many times its clip was redone (committed: it decides file names)


def retakes():
    return json.loads(RETAKES.read_text(encoding="utf-8")) if RETAKES.exists() else {}


def key(text, rt=None):
    v = (retakes() if rt is None else rt).get(text, 0)
    return hashlib.sha1((text if not v else f"{text}|retake{v}").encode("utf-8")).hexdigest()[:12]


def texts():
    """Every Spanish text the app speaks, read from sets.js with node. A right-or-wrong card speaks only its correct sentence."""
    js = r'''
const window={};eval(require("fs").readFileSync(process.argv[1],"utf8"));
const seen=new Set(),out=[];
for(const s of window.SETS_DATA)for(const c of s.c)for(const t of (s.type==="judge"?[c[3]||c[0]]:[c[0],...(c[3]||[]).map(v=>v[0]),...(c[4]||[])]))if(!seen.has(t)){seen.add(t);out.push(t)}
process.stdout.write(JSON.stringify(out));'''
    r = subprocess.run(["node", "-e", js, str(HERE / "sets.js")], capture_output=True, check=True)
    return json.loads(r.stdout.decode("utf-8"))


def cmd_todo():
    WORK.mkdir(exist_ok=True)
    old = json.loads((WORK / "todo.json").read_text(encoding="utf-8")) if (WORK / "todo.json").exists() else []
    n = {r["text"]: r["n"] for r in old}
    rows = list(old)
    for t in texts():
        if t not in n:
            n[t] = len(rows) + 1
            rows.append({"n": n[t], "text": t})
    (WORK / "todo.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} texts in work/todo.json ({len(rows) - len(old)} new)")


def cmd_build():
    OUT.mkdir(exist_ok=True)
    rows = json.loads((WORK / "todo.json").read_text(encoding="utf-8"))
    live = set(texts())
    rt = retakes()
    m, made, missing = {}, 0, []
    for r in rows:
        if r["text"] not in live:
            continue
        src = WORK / "rec" / f"{r['n']}.wav"
        k = key(r["text"], rt)
        dst = OUT / f"{k}.mp3"
        if src.exists():
            if not dst.exists():
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f"adelay={int(LEAD * 1000)}:all=1",
                                "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "48k", str(dst)], check=True)
                made += 1
            m[r["text"]] = k
        elif dst.exists():
            m[r["text"]] = k
        else:
            missing.append(r["text"])
    body = json.dumps(m, ensure_ascii=False, separators=(",", ":"))
    (HERE / "audio.js").write_text("// Lima voice clips, text -> audio/<key>.mp3. Written by make_audio.py; do not edit.\nwindow.AUDIO=" + body + ";\n", encoding="utf-8")
    size = sum(f.stat().st_size for f in OUT.glob("*.mp3"))
    print(f"{len(m)} texts have a clip ({made} new files, {size / 1e6:.1f} MB in audio/); {len(missing)} use the phone's voice")
    for t in missing[:40]:
        print("  ", t)


def cmd_retake(texts_):
    import importlib.util
    spec = importlib.util.spec_from_file_location("rc", "C:/dev/spanish-fluency-map/changes/2026-11-13-card-audio/record_cards.py")
    rc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rc)
    vpath = WORK / "verdicts.json"
    v = json.loads(vpath.read_text(encoding="utf-8"))
    known = {r["text"] for r in json.loads((WORK / "todo.json").read_text(encoding="utf-8"))}
    rt = retakes()
    for t in texts_:
        if t not in known:
            sys.exit(f"not in work/todo.json: {t!r}")
        for j in v.get(rc.key(t), {}).values():
            j["ok"], j["flagged"] = False, True
        rt[t] = rt.get(t, 0) + 1
        print(f"retake {rt[t]}: {t}")
    NL = chr(10)
    vpath.write_text(json.dumps(v, ensure_ascii=False, indent=0) + NL, encoding="utf-8", newline=NL)
    RETAKES.write_text(json.dumps(rt, ensure_ascii=False, indent=1) + NL, encoding="utf-8", newline=NL)
    print("Now record with -Takes 8 (SETS.md), then build.")


if __name__ == "__main__":
    if sys.argv[1] == "retake":
        cmd_retake(sys.argv[2:])
    else:
        {"todo": cmd_todo, "build": cmd_build}[sys.argv[1]]()
