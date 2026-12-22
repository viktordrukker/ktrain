"""Re-records chosen Russian clips with many takes and keeps the best one.
python3 retake.py CLIP [CLIP ...] [--takes 16]   (run by hand when a clip was judged wrong by ear)
Ы syllables are chosen by the second formant, everything else by the recogniser on the finished file."""
import argparse, math, os, shutil, subprocess, sys, zlib
import stage_b as s

SAY = {"sl_42b-41b": ["Ыл.", "Ыыл.", "Ыл!", "Ы-л."], "sl_42b-421": ["Ыс.", "Ыыс.", "Ыс!", "Ы-с."],
       "lw_42b": ["Ы! рысь!", "Ыы! рысь!", "Ы… рысь!", "Ы. Рысь."],
       "rw_41a-41e-410-41b-410": ["Коала.", "Коа́ла.", "Ко-ала.", "Коала!"]}

def worker(a):
    os.environ["CONTENT_JSON"] = str(s.SNAP / "content.json")
    import json, soundfile as sf
    import common
    python_meas = str(s.TTS / "meas/bin/python")
    clips, alts = s.load_clips(); want = clips["ru"]
    final = s.REPO / "v2" / "voice-samples" / "final"
    work = s.TTS / "work" / "retake"; work.mkdir(parents=True, exist_ok=True)
    synth = s.qwen_synth("skazka")
    ref_f0 = common.measure(wav=str(s.HERE / "refs" / "skazka.wav"), mp3=str(work / "ref.mp3"), lang="ru", text="")["f0"]
    idx = s.read_json(final / "ru" / "index.json", {})
    failed = {(f["lang"], f["clip"]): f for f in s.read_json(final / "failed.json", [])}
    for name in a.clips:
        text, variants = want[name], SAY.get(name, [want[name]])
        by_formant = name.startswith("sl_42b") or name == "lw_42b"
        best = None
        for n in range(a.takes):
            said = variants[n % len(variants)]
            raw, mp3 = work / f"{name}.{n}.wav", work / f"{name}.{n}.mp3"
            wav, sr = synth(said, "ru", s.style_of(name), zlib.crc32(f"retake/{name}".encode()) + n)
            sf.write(raw, wav, sr)
            m = common.measure(wav=str(raw), mp3=str(mp3), lang="ru", text=text, alts=alts.get(("ru", name), []))
            if not mp3.exists() or not m["dur"]: continue
            heard = common.measure(asis=True, wav=str(mp3), lang="ru", text=text, alts=alts.get(("ru", name), []))
            st = 12 * math.log2(m["f0"] / ref_f0) if m["f0"] and m["dur"] > 0.8 else 0.0
            f2 = float(subprocess.run([python_meas, str(s.HERE / "formants.py"), str(mp3), *(["--first-word"] if name == "lw_42b" else [])], capture_output=True,
                                      text=True, check=True).stdout.split()[-1]) if by_formant else 0.0
            if by_formant:  # the final consonant must still be there; then the darkest vowel wins
                tail = heard["heard"].lower().strip(" .!?…")
                if name == "lw_42b": ok = "рысь" in tail and m["dur"] < 2.5 and f2 > 0
                else: ok = tail.endswith(text.rstrip(".").lower()[-1]) and 0.25 < m["dur"] < 1.4 and f2 > 0
                score = (not ok, max(f2, 2300), heard["cer"])
            else:
                score = (heard["cer"] > s.OK_CER["ru"], abs(st) > s.MAX_SEMITONES, heard["cer"], abs(st))
            print(f"{name} #{n} said={said} heard={heard['heard']} cer={heard['cer']} f2={f2:.0f} dur={m['dur']}", flush=True)
            if best is None or score < best[0]: best = (score, mp3, heard, f2, st, said)
            if (by_formant and not score[0] and f2 <= 2400) or (not by_formant and not score[0] and not score[1]): break
        _, mp3, heard, f2, st, said = best
        shutil.copyfile(mp3, final / "ru" / f"{name}.mp3")
        idx[name] = f"local:qwen3-skazka|{s.style_of(name)}|{text}"
        failed.pop(("ru", name), None)
        if heard["cer"] > s.OK_CER["ru"]:
            failed[("ru", name)] = {"lang": "ru", "clip": name, "text": text, "heard": heard["heard"], "cer": heard["cer"],
                                    "semitones": round(st, 1), "reason": "words"}
        print(f"CHOSEN {name}: said={said} heard={heard['heard']} f2={f2:.0f}", flush=True)
        s.save_json(final / "ru" / "index.json", idx)
        s.save_json(final / "failed.json", list(failed.values()))

def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("clips", nargs="+")
    ap.add_argument("--takes", type=int, default=16); ap.add_argument("--worker", action="store_true")
    a = ap.parse_args()
    if a.worker: return worker(a)
    s.snapshot(fetch=True)
    sys.exit(subprocess.run([str(s.TTS / "qwen/bin/python"), "-u", __file__, *sys.argv[1:], "--worker"]).returncode)

if __name__ == "__main__":
    main()
