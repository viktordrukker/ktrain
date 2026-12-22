"""Stage B: every clip of the game in the chosen voice. Resumable: run the same command again after any stop.

  python3 stage_b.py qwen3-mama                 # ru + en in Qwen3, uz by VoxCPM2 in the same voice
  python3 stage_b.py voxcpm2-skazka             # all three by VoxCPM2
  options: --only PREFIX.. --limit N --langs ru en uz --out DIR --push-every 200 --no-push --retry-failed --no-fetch

Texts come from the latest origin/v2 (read with git show; nothing is merged). Writes <out>/<lang>/<clip>.mp3,
<out>/<lang>/index.json ("local:<engine>|<style>|<text>") and <out>/failed.json (clips to check by ear)."""
import argparse, importlib.util, json, math, os, re, subprocess, sys, time, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
TTS = Path(os.environ.get("TTS_HOME", "/home/user/tts"))
SNAP = TTS / "stageb"
BRANCH = "v2-voice-en-uz"
VOICE_IDS = ("qwen3-mama", "qwen3-skazka", "voxcpm2-mama", "voxcpm2-skazka")
OK_CER = {"ru": 0.05, "en": 0.05, "uz": 0.2}
MAX_SEMITONES = 6  # a take this far from the voice's own pitch sounds like somebody else

def style_of(name):
    if name == "hello": return "hello"
    if name == "g_evening": return "whisper"
    if name in ("try", "g_slow") or name.startswith(("cr_", "cn_", "cd_")): return "tender"
    if name.startswith("p_") or name == "g_planted" or name.startswith(("lw_", "t_")): return "praise"
    if name.startswith("cm_"): return "serious"
    if name.startswith(("st_", "sm_", "ms_", "wo_", "ca_", "ce_", "tp_", "cw_")): return "story"
    if name.startswith(("l_", "n_", "sl_", "rw_", "c_", "s_", "co_", "ck_", "ch_")) or name in ("g_plus", "g_minus", "g_equals"): return "name"
    return "ask"

def is_short(name, text):
    return name.startswith(("l_", "sl_", "n_")) or len(text.rstrip(".!?")) <= 6

def snapshot(fetch):
    """The newest texts, copied out of origin/v2 so this branch never changes files outside its folders."""
    SNAP.mkdir(parents=True, exist_ok=True)
    if fetch: subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "v2"], check=True)
    for src, dst in (("v2/src/data/content.json", "content.json"), ("v2/tools/build_voice.py", "build_voice.py")):
        data = subprocess.run(["git", "-C", REPO, "show", f"origin/v2:{src}"], check=True, capture_output=True).stdout
        (SNAP / dst).write_bytes(data)

# how an English letter NAME may come back from the recogniser ("B" is heard as "bee")
EN_NAMES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (
    "ay,eh bee,be see,sea dee e,ee ef,eff gee,jee aitch,haitch,atch i,eye jay kay el,ell em en oh,owe pee,pea cue,queue "
    "are,ar es,ess tee,tea you,yu vee double you,doubleyou ex why,wye zee,zed").replace("double you", "doubleu").split()))

def spell_letter(name, text, which=0):
    """The text with its English letter written as a spoken name ("J! juice!" -> "Jay! juice!"), or None."""
    m = re.match(r"(?:l_|lw_|f_)([0-9a-f]+)$", name)
    names = EN_NAMES.get(chr(int(m[1], 16)), "").split(",") if m else []
    if len(names) <= which or not names[which]: return None
    spoken = "double you" if names[which] == "doubleu" else names[which]
    return re.sub(rf"\b{chr(int(m[1], 16))}\b", spoken.capitalize(), text, count=1)

def load_clips():
    spec = importlib.util.spec_from_file_location("bv_snapshot", SNAP / "build_voice.py")
    bv = importlib.util.module_from_spec(spec); spec.loader.exec_module(bv)
    bv.content = json.load(open(SNAP / "content.json", encoding="utf-8"))
    clips, alts = {}, {}
    for lang, L in bv.content["languages"].items():
        clips[lang] = bv.clips(lang, L)
        for u in L["units"]:  # ASR writes the sound "бэ" as "Б" or "бе"
            n = f"l_{bv.fid(u['id'])}"
            if n in clips[lang]:
                alts[(lang, n)] = [u["label"], clips[lang][n].replace("э", "е").replace("Э", "Е")]
                if lang == "en": alts[(lang, n)] += EN_NAMES.get(u["label"], "").split(",")
    for n, t in clips.get("en", {}).items():
        extra = [x for x in (spell_letter(n, t, i) for i in range(3)) if x]
        if "mum" in t.lower(): extra.append(re.sub("(?i)mum", "mom", t))  # the recogniser writes American
        if t == "Bee.": extra.append("B.")
        if extra: alts[("en", n)] = alts.get(("en", n), []) + extra
    return clips, alts

def save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=0), encoding="utf-8")
    tmp.replace(path)  # a kill in the middle never leaves half a file

def read_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

def git_push(out, note):
    """Commit the output folder and push it. A failed push is reported and tried again next time."""
    def git(*a): return subprocess.run(["git", "-C", str(out), *a], capture_output=True, text=True)
    branch = git("branch", "--show-current").stdout.strip()
    if branch != BRANCH:
        print(f"NOT pushing: branch is {branch}, not {BRANCH}", flush=True); return False
    git("add", "-A", "--", ".")
    if git("diff", "--cached", "--quiet", "--", ".").returncode:
        r = git("commit", "-q", "-m", f"voice: {note}\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\n"
                "Claude-Session: https://claude.ai/code/session_01NDKxbFYRdDG5ZSqesjUBKH", "--", ".")
        if r.returncode: print("commit failed:", r.stderr, flush=True); return False
    for wait in (0, 2, 4, 8, 16):
        time.sleep(wait)
        r = git("push", "-q", "-u", "origin", BRANCH)
        if not r.returncode: print("pushed:", note, flush=True); return True
    print("push failed (will retry later):", r.stderr[-400:], flush=True); return False

# ---------------------------------------------------------------- one worker process per venv
def qwen_synth(voice):
    import numpy as np, torch
    from qwen_tts import Qwen3TTSModel
    from voices import REF_TEXT
    torch.set_num_threads(4)
    from huggingface_hub import snapshot_download
    # a local folder, so a restart never depends on the model hub being reachable (it rate-limits anonymous users)
    m = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-Base"), device_map="cpu", dtype=torch.float32)
    prompt = m.create_voice_clone_prompt(ref_audio=str(HERE / "refs" / f"{voice}.wav"), ref_text=REF_TEXT, x_vector_only_mode=False)
    def synth(text, lang, style, seed):
        torch.manual_seed(seed)
        wavs, sr = m.generate_voice_clone(text=text, language={"ru": "Russian", "en": "English"}[lang],
                                          voice_clone_prompt=prompt, max_new_tokens=min(2000, 60 + len(text) * 3))
        return np.asarray(wavs[0], dtype=np.float32), sr
    return synth

def vox_synth(ref):
    import numpy as np, torch
    from huggingface_hub import snapshot_download
    if not hasattr(torch.jit, "script"): torch.jit.script = lambda f: f
    from voxcpm.core import VoxCPM
    from voxcpm.model.voxcpm2 import LoRAConfig
    from voices import STYLE
    torch.set_num_threads(4)
    lora = Path(snapshot_download("Anadilorg/Anadil_Uzbek_TTS", allow_patterns=["lora_config.json", "lora_weights.safetensors"]))
    cfg = LoRAConfig(**json.load(open(lora / "lora_config.json", encoding="utf-8"))["lora_config"])
    m = VoxCPM.from_pretrained(hf_model_id="openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu",
                               lora_config=cfg, lora_weights_path=str(lora / "lora_weights.safetensors"))
    def synth(text, lang, style, seed):
        m.set_lora_enabled(lang == "uz")
        if lang == "uz": text = text.replace("ʻ", "‘").replace("ʼ", "’")
        torch.manual_seed(seed)
        wav = m.generate(text=f"({STYLE[style]}){text}", reference_wav_path=str(ref), cfg_value=2.0, inference_timesteps=10,
                         normalize=False, max_len=min(1200, 60 + len(text) * 4), min_len=2)
        return np.asarray(wav, dtype=np.float32), m.tts_model.sample_rate
    return synth

def worker(a, engine, langs):
    os.environ["CONTENT_JSON"] = str(SNAP / "content.json")
    import soundfile as sf
    import common
    family, voice = a.voice.split("-")
    ref = HERE / "refs" / (f"{voice}.wav" if family == "qwen3" else f"vox-{voice}.wav")
    clips, alts = load_clips()
    label = f"voxcpm2-uz-{voice}" if engine == "voxcpm2" and family == "qwen3" else f"{engine}-{voice}"
    out = Path(a.out).resolve()
    failed = {(f["lang"], f["clip"]): f for f in read_json(out / "failed.json", [])}
    work = TTS / "work" / "stageb"; work.mkdir(parents=True, exist_ok=True)
    todo = []
    for lang in langs:
        want, d = clips[lang], out / lang
        idx = {k: v for k, v in read_json(d / "index.json", {}).items() if k in want}
        for f in d.glob("*.mp3"):
            if f.stem not in want: f.unlink()  # clip no longer in the game
        failed = {k: v for k, v in failed.items() if k[0] != lang or k[1] in want}
        if (d / "scores.json").exists():
            save_json(d / "scores.json", {k: v for k, v in read_json(d / "scores.json", {}).items() if k in want})
        names = [n for n in want if (not a.only or n.startswith(tuple(a.only))) and (not a.names or n in a.names)][: a.limit]
        for n in names:
            value = f"local:{label}|{style_of(n)}|{want[n]}"
            if idx.get(n) == value and (d / f"{n}.mp3").exists() and not (a.retry_failed and (lang, n) in failed): continue
            todo.append((lang, n, want[n], value))
    print(f"{engine} {langs}: {len(todo)} clips to make", flush=True)
    if not todo: return
    synth = qwen_synth(voice) if engine == "qwen3" else vox_synth(ref)
    ref_f0 = common.measure(wav=str(ref), mp3=str(work / "ref.mp3"), lang="ru", text="")["f0"]
    start, since_push = time.time(), 0
    last = start
    for i, (lang, name, text, value) in enumerate(todo, 1):
        style, takes = style_of(name), []
        for n in range(6 if is_short(name, text) else 4):
            carrier = n >= 4
            said = common.CARRIER[lang].format(t=text) if carrier else text
            if lang == "en" and n % 2:  # a bare "Y." comes out as "E", "J! juice!" loses the J: spell the name
                said = said.replace(text, spell_letter(name, text) or text)
            if lang == "uz" and n % 2: said = said.replace("ʻ", "'")  # neither spelling of oʻ/gʻ always wins: try both
            raw, mp3 = work / f"take{n}.wav", work / f"take{n}.mp3"
            try:
                wav, sr = synth(said, lang, style, zlib.crc32(f"{a.voice}/{lang}/{name}".encode()) + n + (100 if a.retry_failed else 0))
                sf.write(raw, wav, sr)
                m = common.measure(wav=str(raw), mp3=str(mp3), lang=lang, text=text, carrier=carrier, alts=alts.get((lang, name), []))
            except (RuntimeError, ValueError) as err:
                if "measure worker died" in str(err): raise
                print(f"  {lang} {name} take {n} error: {err}", flush=True); continue
            if not mp3.exists() or m["dur"] == 0: continue
            st = 12 * math.log2(m["f0"] / ref_f0) if m["f0"] and ref_f0 and m["dur"] > 0.8 else 0.0
            drags = is_short(name, text) and m["dur"] > 1.2 + 0.18 * len(text)  # "o, o, o..." transcribes as fine
            wrong, off = m["cer"] > OK_CER[lang] or drags, abs(st) > MAX_SEMITONES
            unmarked = m.get("lost", 0) > (0 if is_short(name, text) else 0.34)
            takes.append(((wrong, off, unmarked, m.get("lost", 0), m["cer"], abs(st)), m, st, mp3.read_bytes()))
            mp3.unlink()
            if not wrong and not off and not unmarked: break
        d = out / lang; d.mkdir(parents=True, exist_ok=True)
        idx = read_json(d / "index.json", {})
        failed.pop((lang, name), None)
        if takes:
            (wrong, off, _, lost, c, _), m, st, data = min(takes, key=lambda t: t[0])
            (d / f"{name}.mp3").write_bytes(data)
            scores = read_json(d / "scores.json", {})
            scores[name] = {"cer": c, "heard": m["heard"], "heard2": m.get("heard2"), "takes": len(takes), "semitones": round(st, 1), "lost": lost, "dur": m["dur"]}
            save_json(d / "scores.json", scores)
            idx[name] = value
            if wrong or off:
                failed[(lang, name)] = {"lang": lang, "clip": name, "text": text, "heard": m["heard"], "heard2": m.get("heard2"), "cer": c,
                                        "semitones": round(st, 1), "reason": "words" if wrong else "pitch"}
        else:
            idx.pop(name, None); (d / f"{name}.mp3").unlink(missing_ok=True)
            failed[(lang, name)] = {"lang": lang, "clip": name, "text": text, "reason": "no audio"}
        save_json(d / "index.json", idx)
        save_json(out / "failed.json", list(failed.values()))
        spent = read_json(out / "hours.json", {})
        now = time.time()
        spent[lang] = round(spent.get(lang, 0) + (now - last) / 3600, 4); last = now
        save_json(out / "hours.json", spent)
        left = (time.time() - start) / i * (len(todo) - i) / 3600
        print(f"{i}/{len(todo)} {lang} {name} takes={len(takes)} {'CHECK' if (lang, name) in failed else 'ok'} ~{left:.1f}h left", flush=True)
        since_push += 1
        if not a.no_push and since_push >= a.push_every:
            if git_push(out, f"{a.voice}, {i}/{len(todo)} of {' '.join(langs)}"): since_push = 0
    if not a.no_push: git_push(out, f"{a.voice}, {' '.join(langs)} done, {len(failed)} to check")

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice", choices=VOICE_IDS)
    ap.add_argument("--langs", nargs="+", default=["ru", "en", "uz"], choices=["ru", "en", "uz"])
    ap.add_argument("--only", nargs="+"); ap.add_argument("--limit", type=int)
    ap.add_argument("--names", nargs="+", help="exact clip names (for a trial run)")
    ap.add_argument("--out", default=str(REPO / "v2" / "voice-final"))
    ap.add_argument("--push-every", type=int, default=200)
    ap.add_argument("--no-push", action="store_true"); ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--no-fetch", action="store_true"); ap.add_argument("--worker", choices=["qwen3", "voxcpm2"])
    a = ap.parse_args(argv)
    if a.worker: return worker(a, a.worker, a.langs)
    snapshot(not a.no_fetch)
    plan = {"qwen3": [l for l in a.langs if l != "uz"], "voxcpm2": [l for l in a.langs if l == "uz"]} \
        if a.voice.startswith("qwen3") else {"voxcpm2": a.langs}
    for engine, langs in plan.items():
        if not langs: continue
        py = TTS / ("qwen" if engine == "qwen3" else "vox") / "bin/python"
        args = list(sys.argv[1:] if argv is None else argv)
        r = subprocess.run([str(py), "-u", __file__, *args, "--worker", engine, "--langs", *langs],
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        if r.returncode: sys.exit(r.returncode)

if __name__ == "__main__":
    main()
