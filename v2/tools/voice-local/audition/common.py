"""Shared loop of the engine scripts: generate, measure, retry, keep the best take, record it. Resumable."""
import json, os, subprocess, time, zlib
from pathlib import Path
import soundfile as sf

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[2]
OUT = V2 / "voice-samples"
TTS = Path(os.environ.get("TTS_HOME", "/home/user/tts"))
WORK = TTS / "work"
OK_CER = {"ru": 0.05, "en": 0.05, "uz": 0.2}
CARRIER = {"ru": "Слушай внимательно... {t}", "en": "Listen carefully... {t}", "uz": "Diqqat bilan tingla... {t}"}
_meas = None

def measure(**q):
    global _meas
    if _meas is None:
        _meas = subprocess.Popen([str(TTS / "meas/bin/python"), str(HERE / "measure.py")],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    _meas.stdin.write(json.dumps(q, ensure_ascii=False) + "\n"); _meas.stdin.flush()
    line = _meas.stdout.readline()
    if not line: raise RuntimeError("measure worker died")
    return json.loads(line)

def jobs(langs):
    return [j for j in json.load(open(HERE / "jobs.json", encoding="utf-8")) if j["lang"] in langs]

def run(vid, engine, voice, licence, notes, langs, synth):
    """synth(text, job, seed) -> (float32 mono array, sample rate)."""
    d = OUT / vid; d.mkdir(parents=True, exist_ok=True)
    rec_path = d / "clips.json"
    done = {(c["lang"], c["name"]): c for c in json.load(open(rec_path, encoding="utf-8"))} if rec_path.exists() else {}
    for j in jobs(langs):
        lang, name, text = j["lang"], j["name"], j["text"]
        if (lang, name) in done: continue
        short = len(text.rstrip(".!?")) <= 6
        takes, gen_s, aud_s = [], 0.0, 0.0
        for n in range(6 if short else 4):  # first try + 3 retries; short clips get 2 more inside a carrier phrase
            carrier = n >= 4
            said = CARRIER[lang].format(t=text) if carrier else text
            t0 = time.time()
            wav, sr = synth(said, j, zlib.crc32(f"{vid}/{lang}/{name}".encode()) + n)
            took = time.time() - t0
            gen_s += took; aud_s += len(wav) / sr
            raw = WORK / vid / lang / f"{name}.{n}.wav"; raw.parent.mkdir(parents=True, exist_ok=True)
            sf.write(raw, wav, sr)
            mp3 = WORK / vid / lang / f"{name}.{n}.mp3"
            m = measure(wav=str(raw), mp3=str(mp3), lang=lang, text=text, carrier=carrier)
            m.update(take=n, carrier=carrier, mp3=mp3)
            takes.append(m)
            print(f"{vid} {lang} {name} #{n} cer={m['cer']} f0={m['f0']} sd={m['f0_sd']} {took:.0f}s for {len(wav) / sr:.1f}s | {m['heard']}", flush=True)
            if m["cer"] <= OK_CER[lang]: break
        best = min(takes, key=lambda m: m["cer"])
        out = d / lang / f"{name}.mp3"; out.parent.mkdir(exist_ok=True)
        out.write_bytes(best["mp3"].read_bytes())
        done[(lang, name)] = {"lang": lang, "name": name, "text": text, "cer": best["cer"], "f0_sd": best["f0_sd"],
                              "f0": best["f0"], "heard": best["heard"], "takes": len(takes), "carrier": best["carrier"],
                              "gen_s": round(gen_s, 1), "audio_s": round(aud_s, 1)}
        json.dump(list(done.values()), open(rec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        write_index(vid, engine, voice, licence, notes, list(done.values()))

def write_index(vid, engine, voice, licence, notes, clips):
    p = OUT / "index.json"
    idx = json.load(open(p, encoding="utf-8")) if p.exists() else []
    rtf = sum(c["gen_s"] for c in clips) / max(sum(c["audio_s"] for c in clips), 0.1)
    e = {"id": vid, "engine": engine, "voice": voice, "licence": licence, "notes": notes, "rtf": round(rtf, 1),
         "clips": [{k: c[k] for k in ("lang", "name", "text", "cer", "f0_sd")} for c in clips]}
    idx = [x for x in idx if x["id"] != vid] + [e]
    json.dump(idx, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
