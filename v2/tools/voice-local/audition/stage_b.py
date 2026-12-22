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
BRANCH = "v2-voice-samples"
VOICE_IDS = ("qwen3-mama", "qwen3-skazka", "voxcpm2-mama", "voxcpm2-skazka")
OK_CER = {"ru": 0.05, "en": 0.05, "uz": 0.2}
MAX_SEMITONES = 6  # a take this far from the voice's own pitch sounds like somebody else

def style_of(name):
    if name == "hello": return "hello"
    if name == "g_evening": return "whisper"
    if name in ("try", "g_slow") or name.startswith(("cr_", "cn_", "cd_")): return "tender"
    if name.startswith("p_") or name == "g_planted" or name.startswith(("lw_", "t_")): return "praise"
    if name.startswith("cm_"): return "serious"
    if name.startswith(("st_", "sm_", "ms_", "ca_", "ce_", "tp_", "cw_")): return "story"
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

def load_clips():
    spec = importlib.util.spec_from_file_location("bv_snapshot", SNAP / "build_voice.py")
    bv = importlib.util.module_from_spec(spec); spec.loader.exec_module(bv)
    bv.content = json.load(open(SNAP / "content.json", encoding="utf-8"))
    clips, alts = {}, {}
    for lang, L in bv.content["languages"].items():
        clips[lang] = bv.clips(lang, L)
        for u in L["units"]:  # ASR writes the sound "бэ" as "Б" or "бе", alone or inside a phrase
            uid, label = bv.fid(u["id"]), u["label"]
            said = u["label"] if lang == "en" else u["name"]
            for n in (f"l_{uid}", f"lw_{uid}", f"f_{uid}", f"fl_{uid}"):
                if n not in clips[lang]: continue
                text = clips[lang][n]
                as_letter = re.sub(rf"(?<!\w){re.escape(said)}(?!\w)", lambda m: label, text, flags=re.I)
                alts[(lang, n)] = [v.replace("э", "е").replace("Э", "Е") for v in (text, as_letter)] + [as_letter]
                if n.startswith("l_"): alts[(lang, n)].append(label)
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
                "Claude-Session: https://claude.ai/code/session_01NDKxbFYrRp4DNk6MsKP7zc", "--", ".")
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
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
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
        if d.is_dir(): save_json(d / "index.json", idx)  # drop removed clips from the list too
        failed = {k: v for k, v in failed.items() if k[0] != lang or k[1] in want}
        if out.is_dir(): save_json(out / "failed.json", list(failed.values()))
        names = [n for n in want if not a.only or n.startswith(tuple(a.only))][: a.limit]
        for n in names:
            value = f"local:{label}|{style_of(n)}|{want[n]}"
            if idx.get(n) == value and (d / f"{n}.mp3").exists() and not (a.retry_failed and (lang, n) in failed): continue
            todo.append((lang, n, want[n], value))
    print(f"{engine} {langs}: {len(todo)} clips to make", flush=True)
    if not todo: return
    synth = qwen_synth(voice) if engine == "qwen3" else vox_synth(ref)
    ref_f0 = common.measure(wav=str(ref), mp3=str(work / "ref.mp3"), lang="ru", text="")["f0"]
    start, since_push = time.time(), 0
    for i, (lang, name, text, value) in enumerate(todo, 1):
        style, takes = style_of(name), []
        for n in range(6 if is_short(name, text) else 4):
            carrier = n >= 4
            said = common.CARRIER[lang].format(t=text) if carrier else text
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
            wrong, off = m["cer"] > OK_CER[lang], abs(st) > MAX_SEMITONES
            takes.append(((wrong, off, m["cer"], abs(st)), m, st, mp3.read_bytes()))
            mp3.unlink()
            if not wrong and not off: break
        d = out / lang; d.mkdir(parents=True, exist_ok=True)
        idx = read_json(d / "index.json", {})
        failed.pop((lang, name), None)
        if takes:
            (wrong, off, c, _), m, st, data = min(takes, key=lambda t: t[0])
            (d / f"{name}.mp3").write_bytes(data)
            idx[name] = value
            if wrong or off:
                failed[(lang, name)] = {"lang": lang, "clip": name, "text": text, "heard": m["heard"], "cer": c,
                                        "semitones": round(st, 1), "reason": "words" if wrong else "pitch"}
        else:
            idx.pop(name, None); (d / f"{name}.mp3").unlink(missing_ok=True)
            failed[(lang, name)] = {"lang": lang, "clip": name, "text": text, "reason": "no audio"}
        save_json(d / "index.json", idx)
        save_json(out / "failed.json", list(failed.values()))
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
    ap.add_argument("--out", default=str(REPO / "v2" / "voice-samples" / "final"))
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
