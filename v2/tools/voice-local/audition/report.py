"""Independent check of the finished clips: transcribes every saved mp3 again and writes final/REPORT.md.
python3 report.py ru [--limit N]   (run with the meas venv's python or any python; it starts the measure worker)"""
import argparse, hashlib, json, math, os, sys, tempfile
from collections import defaultdict
from pathlib import Path
import stage_b as s

KIND = {"sl": "syllables", "l": "single letters", "n": "numbers", "rw": "reading words"}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("lang"); ap.add_argument("--limit", type=int); ap.add_argument("--voice", default="qwen3-skazka")
    a = ap.parse_args(); lang = a.lang
    s.snapshot(fetch=False); os.environ["CONTENT_JSON"] = str(s.SNAP / "content.json")
    import common
    clips, alts = s.load_clips(); want = clips[lang]
    final = s.REPO / "v2" / "voice-samples" / "final"
    ref = s.HERE / "refs" / f"{a.voice.split('-')[1]}.wav"
    by, doubtful, missing = defaultdict(list), [], []
    # every result is remembered, so a run that is cut off continues where it stopped
    cache_file = s.TTS / f"report-cache-{lang}.jsonl"
    cache = {}
    if cache_file.exists():
        for line in cache_file.read_text(encoding="utf-8").splitlines():
            try: k, v = json.loads(line); cache[k] = v
            except ValueError: pass  # a half-written last line
    with tempfile.TemporaryDirectory() as tmp:
        ref_f0 = common.measure(wav=str(ref), mp3=f"{tmp}/r.mp3", lang="ru", text="")["f0"]
        for i, (name, text) in enumerate(list(want.items())[: a.limit], 1):
            p = final / lang / f"{name}.mp3"
            if not p.exists(): missing.append(name); continue
            alt = alts.get((lang, name), [])
            key = hashlib.sha1(p.read_bytes() + json.dumps([text, alt]).encode()).hexdigest()
            m = cache.get(key)
            if m is None:
                m = common.measure(wav=str(p), mp3=f"{tmp}/c.mp3", lang=lang, text=text, alts=alt)
                with cache_file.open("a", encoding="utf-8") as c: c.write(json.dumps([key, m]) + "\n")
            if i % 50 == 0: print(f"checked {i}/{len(want)}", flush=True)
            if m["cer"] > s.OK_CER[lang]:  # second opinion on the shipped file itself
                m = {**m, **common.measure(asis=True, wav=str(p), lang=lang, text=text, alts=alt)}
            st = 12 * math.log2(m["f0"] / ref_f0) if m["f0"] and m["dur"] > 0.8 else 0.0
            kind = name.split("_")[0]
            by[KIND.get(kind, "other phrases")].append(m["cer"])
            why = "words" if m["cer"] > s.OK_CER[lang] else "pitch" if abs(st) > s.MAX_SEMITONES else None
            if why: doubtful.append((KIND.get(kind, "other phrases"), name, text, m["heard"], m["cer"], st, why))
    total = sum(map(len, by.values()))
    out = [f"# {lang}: {a.voice}", "", f"Clips: {total} of {len(want)}" + (f", missing {len(missing)}: {', '.join(missing[:30])}" if missing else ""),
           f"Doubtful: {len(doubtful)}", "", "| Clip type | Clips | Mean character error | Doubtful |", "|---|---|---|---|"]
    for k, v in sorted(by.items()):
        out.append(f"| {k} | {len(v)} | {sum(v) / len(v):.1%} | {sum(d[0] == k for d in doubtful)} |")
    out += ["", "A short clip can fail only because the recogniser is unsure of one syllable: listen before redoing.", "",
            "| Type | Clip | Text | Heard | Error | Semitones | Why |", "|---|---|---|---|---|---|---|"]
    out += [f"| {k} | {n} | {t} | {h.replace('|', ' ')} | {c:.0%} | {st:+.1f} | {w} |" for k, n, t, h, c, st, w in sorted(doubtful)]
    name = "REPORT.md" if lang == "ru" else f"REPORT-{lang}.md"
    (final / name).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:14])); print("->", final / name)

if __name__ == "__main__":
    main()
