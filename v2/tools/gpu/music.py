"""Music for ktrain v2, start to finish: takes, loops, measurements, choice. Stop it at any time and run it again: ready takes are kept.
  python music.py                 all six themes, five takes each
  python music.py path focus      only these themes
  python music.py --choose path=3 a take chosen by ear
  python music.py --dry-run       no model and no video card: tests everything else in ./work-dry
"""
import argparse, glob, json, os, shutil, sys, time, traceback
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ["PATH"] = os.path.join(HERE, "bin") + os.pathsep + os.environ["PATH"]
import music_make as mk
THEMES = ["path", "focus", "valley", "film", "evening", "night"]
ACE, AST = "ACE-Music/acestep-v15-xl-turbo-diffusers", "MIT/ast-finetuned-audioset-10-10-0.4593"
BRIGHT = dict(path=520, focus=400, valley=560, film=480, evening=360, night=400)      # wanted spectral centroid, Hz
BUSY = dict(path=1.6, focus=.6, valley=2.0, film=1.2, evening=.8, night=1.0)          # wanted note starts per second, at most

def score(t, m):
    """smaller is better; the second value says what breaks the brief"""
    bad = [w for w, x in (("voice", m["voice"] > .15), ("drums", m["drums"] > .15), ("loudness", not -24.05 <= m["lufs"] <= -21.95), ("peak", m["peak"] > -3),
        ("length", not 80 <= m["sec"] <= 120), ("size", m["kb"] > 1600), ("seam level", abs(m["seam_step_db"]) > 5), ("hole", m["quiet_gap_db"] < -14), ("treble", m["hf8k_db"] > -30), ("gap", m["gap_samples"] != 0)) if x]
    s = 10 * len(bad) + 6 * m["voice"] + 6 * m["drums"] + 3 * m["noise"] + abs(m["centroid"] - BRIGHT[t]) / 300 + max(0, m["onsets_per_s"] - BUSY[t]) * 1.5
    s += m["attack_p99"] / 4 + m["perc"] * 4 + m["swell_db"] / 6 + abs(m["seam_step_db"]) / 4 + max(0, .6 - m["loop_match"]) + m["lra"] / 8
    return round(float(s), 2), bad

def awake():
    """Windows must not fall asleep while this program runs; the setting ends with the program"""
    if os.name == "nt": __import__("ctypes").windll.kernel32.SetThreadExecutionState(0x80000001)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("themes", nargs="*"); ap.add_argument("--takes", type=int, default=5); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--choose", nargs="*", default=[])
    a = ap.parse_args(); awake(); themes = a.themes or THEMES; assert set(themes) <= set(THEMES), f"themes: {THEMES}"
    work = os.path.join(HERE, "work-dry" if a.dry_run else "work"); raw, cut = f"{work}/raw", f"{work}/music"
    dest = f"{work}/media/music" if a.dry_run else os.path.abspath(f"{HERE}/../../media/music")
    for d in (raw, cut, dest + "/alt"): os.makedirs(d, exist_ok=True)
    pick_f = f"{work}/chosen.json"; pick = json.load(open(pick_f)) if os.path.exists(pick_f) else {}
    for c in a.choose: t, n = c.split("="); assert t in THEMES; pick[t] = int(n)
    json.dump(pick, open(pick_f, "w"))
    from music_master import make_tagger, one, save
    db = f"{cut}/measure.json"; res = json.load(open(db, encoding="utf-8")) if os.path.exists(db) else {}
    pipe = tag = None; failed = []
    get = lambda r: __import__("huggingface_hub").snapshot_download(r, local_dir=f"{HERE}/models/{r.split('/')[1]}")
    for t in themes:                                                                     # a theme is published as soon as its takes are ready
        for i in range(a.takes):
            k = f"{t}-{i+1}"; f = f"{raw}/{k}.wav"
            try:
                if not os.path.exists(f):
                    t0 = time.time()
                    if a.dry_run: mk.fake(t, i, f)
                    else:
                        pipe = pipe or mk.load(get(ACE)); mk.make(pipe, t, i, f)
                    print(f"take {k}: {time.time()-t0:.0f} s", flush=True)
                if k not in res or not os.path.exists(f"{cut}/{k}.mp3"):
                    if tag is None: tag = (lambda y: dict(voice=0., drums=0., noise=0., heard="dry run")) if a.dry_run else make_tagger(get(AST))
                    res[k] = one(f, cut, tag); save(db, res)
            except Exception: failed.append(k); traceback.print_exc()
        done = {k: score(t, res[k]) for k in (f"{t}-{i+1}" for i in range(a.takes)) if k in res}
        if not done: continue
        best = f"{t}-{pick[t]}" if t in pick else min(done, key=lambda k: done[k][0])
        if best not in done: print(f"!! {best} is not ready"); continue
        shutil.copy(f"{cut}/{best}.mp3", f"{dest}/{t}.mp3")
        for k in done: shutil.copy(f"{cut}/{k}.mp3", f"{dest}/alt/{k}.mp3")
        for k, (s, bad) in sorted(done.items(), key=lambda x: x[1][0]):
            m = res[k]; print(f"  {'*' if k == best else ' '} {k}: {s:5}  {m['sec']} s, {m['lufs']} LUFS, peak {m['peak']}, centroid {m['centroid']}, starts/s {m['onsets_per_s']}, voice {m['voice']}, drums {m['drums']}  {'BAD: ' + ', '.join(bad) if bad else 'ok'} | {m['heard']}")
        table = json.load(open(f"{dest}/measure.json", encoding="utf-8")) if os.path.exists(f"{dest}/measure.json") else {}
        table[t] = dict(chosen=best, by="ear" if t in pick else "measurements", takes={k: dict(res[k], score=s, bad=b) for k, (s, b) in done.items()}); save(f"{dest}/measure.json", table)
        print(f"ready: {dest}/{t}.mp3 = {best}\n", flush=True)
    if failed: sys.exit("failed: " + ", ".join(failed) + ". Run again: only these will be made.")
if __name__ == "__main__": main()
