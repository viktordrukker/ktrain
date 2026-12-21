"""Warm, expressive voice for ktrain v2, made locally (laptop with a GPU, or Apple Silicon).

Engines (--engine):
  voxcpm2     openbmb/VoxCPM2 (Apache-2.0): voice design + cloning with emotion words; RU, EN, and UZ via
              the Anadilorg/Anadil_Uzbek_TTS LoRA (MIT). Default; needed for 'design'.
  chatterbox  ResembleAI Chatterbox multilingual (MIT): clones the chosen voice, emotion "exaggeration" knob; RU, EN.
              Needs its own venv (pins torch 2.6): see README.

Steps (run from the v2/ folder):
  python tools/voice-local/make_voice.py design          # 4 candidate voices per language  -> voice-local-out/design/index.html
  python tools/voice-local/make_voice.py pick ru 2       # choose one (or: pick ru path/to/mom.wav — your own 8-15 s recording)
  python tools/voice-local/make_voice.py sample          # ~16 typical phrases per language with emotions -> voice-local-out/sample/<engine>/index.html
  python tools/voice-local/make_voice.py all             # every clip of the game -> public/assets/voice/<lang>/  (resumable)

Each clip gets an emotion by its role: questions sound gentle and inviting, praise sounds delighted,
"try again" sounds soft and reassuring. Names and texts come from tools/build_voice.py (same as the game)."""
import argparse, html, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

import numpy as np
import soundfile as sf

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2 / "tools"))
import build_voice as bv  # noqa: E402  (clip names/texts shared with the Edge pipeline)

OUT = V2 / "voice-local-out"
REFS = V2 / "tools" / "voice-local" / "refs"
VOICE_DIR = V2 / "public" / "assets" / "voice"
LANGS = ("ru", "en", "uz")
CB_LANGS = ("ru", "en")
# Chatterbox: emotion strength per role (0.25 calm .. 2.0 dramatic); low cfg keeps the pace natural
CB_EXAGGERATION = {"name": 0.5, "cheer": 0.65, "ask": 0.55, "praise": 0.7, "comfort": 0.4, "hello": 0.7, "story": 0.6}

# ---------------------------------------------------------------- the voice and its emotions
VOICE = ("A young woman, warm, soft and tender voice, a loving kindergarten teacher talking to a "
         "three-year-old girl, smiling while speaking, slow and very clear pronunciation")
STYLES = {
    "name":    "clear, friendly, calm, smiling",
    "cheer":   "warm, glad, smiling, calm",
    "ask":     "gentle, warm, curious, inviting",
    "praise":  "warm, proud, loving, quietly happy",
    "story":   "calm, warm storyteller, soft and interested",
    "comfort": "soft, tender, kind, reassuring, slow, almost whispering",
    "hello":   "warm, loving, joyful greeting",
}
REF_TEXT = {  # what each candidate voice says (8-10 s)
    "ru": "Привет, солнышко! Давай поиграем вместе. Посмотри, какой у нас весёлый жираф! Ты у меня такая умница!",
    "en": "Hello, sunshine! Let's play together. Look, what a funny giraffe! You are so clever, I'm proud of you!",
    "uz": "Salom, quyoshim! Keling, birga o‘ynaymiz. Qara, qanday quvnoq jirafa! Sen juda aqllisan, barakalla!",
}

def style_of(name: str) -> str:
    if name == "hello": return "hello"
    if name in ("try", "g_slow", "g_evening", "fh_sad", "fh_scared", "fh_angry"): return "comfort"
    if name.startswith(("or_", "fe_", "fh_", "ms_")): return "story"
    if name in ("g_planted",) or name.startswith(("p_", "wd_")): return "praise"
    if name.startswith(("l_", "d_")): return "name"
    if name.startswith(("lw_", "v_", "c_", "s_", "t_")) or name in ("g_count", "g_introFree"): return "cheer"
    return "ask"  # f_, fd_, bw_, vw_, cw_, sw_, fl_, g_* questions

def model_text(lang: str, text: str) -> str:
    if lang == "uz":  # the Uzbek LoRA was trained on Common Voice text: oʻ/gʻ written with U+2018
        text = text.replace("ʻ", "‘").replace("ʼ", "’").replace("'", "’")
    return text

# ---------------------------------------------------------------- model
def pick_device(args):
    import torch
    dev = args.device
    if dev == "auto":
        dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    return dev

_cb = None
def cb_model(args):
    global _cb
    if _cb is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        dev = pick_device(args)
        print(f"chatterbox on {dev}", flush=True)
        _cb = ChatterboxMultilingualTTS.from_pretrained(device=dev)
    return _cb

_model = None
def model(args):
    global _model
    if _model is None:
        from huggingface_hub import snapshot_download
        from voxcpm.core import VoxCPM
        from voxcpm.model.voxcpm2 import LoRAConfig
        dev = pick_device(args)
        print(f"device: {dev}" + ("  (CPU is slow: expect ~10-30 s per clip)" if dev == "cpu" else ""), flush=True)
        lora = Path(snapshot_download("Anadilorg/Anadil_Uzbek_TTS", allow_patterns=["lora_config.json", "lora_weights.safetensors"]))
        cfg = LoRAConfig(**json.load(open(lora / "lora_config.json", encoding="utf-8"))["lora_config"])
        _model = VoxCPM.from_pretrained(hf_model_id="openbmb/VoxCPM2", load_denoiser=False, optimize=args.optimize,
                                        device=dev, lora_config=cfg, lora_weights_path=str(lora / "lora_weights.safetensors"))
    return _model

def synth(args, lang: str, text: str, style: str | None, ref: Path | None) -> tuple[np.ndarray, int]:
    if args.engine == "chatterbox":
        if lang not in CB_LANGS: sys.exit(f"chatterbox has no {lang}; use --engine voxcpm2 for it")
        m = cb_model(args)
        role = next((k for k, v in STYLES.items() if v == style), "name")
        wav = m.generate(text, language_id=lang, audio_prompt_path=str(ref) if ref else None,
                         exaggeration=CB_EXAGGERATION[role] * args.emotion, cfg_weight=0.3, temperature=0.8)
        return wav.squeeze(0).cpu().numpy().astype(np.float32), m.sr
    m = model(args)
    m.set_lora_enabled(lang == "uz")
    ctl = style if ref is not None else f"{VOICE}; {style}" if style else VOICE
    t = model_text(lang, text)
    if ctl and not (lang == "uz" and args.uz_plain): t = f"({ctl}){t}"
    wav = m.generate(text=t, reference_wav_path=str(ref) if ref else None, cfg_value=args.cfg,
                     inference_timesteps=args.steps, normalize=False, max_len=1200, min_len=2)
    return np.asarray(wav, dtype=np.float32), m.tts_model.sample_rate

def level(wav: np.ndarray) -> np.ndarray:
    """Same loudness for every clip: RMS of the voiced part to -20 dBFS, peaks below -1 dBFS."""
    if not len(wav): return wav
    a = np.abs(wav); voiced = wav[a > a.max() * 0.05]
    rms = float(np.sqrt(np.mean(voiced ** 2))) if len(voiced) else 1e-4
    wav = wav * (0.1 / max(rms, 1e-4))
    peak = float(np.abs(wav).max())
    return wav * (0.89 / peak) if peak > 0.89 else wav

def write_mp3(wav: np.ndarray, sr: int, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "x.wav"
        sf.write(tmp, level(wav), sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-ac", "1", "-ar", "24000", "-b:a", "48k", str(path)], check=True)

def all_clips() -> dict[str, dict[str, str]]:
    content = json.load(open(V2 / "src" / "data" / "content.json", encoding="utf-8"))
    bv.content = content
    return {lang: bv.clips(lang, L) for lang, L in content["languages"].items()}

def ref_for(lang: str) -> Path:
    p = REFS / f"{lang}.wav"
    if not p.exists(): sys.exit(f"No voice chosen for {lang}. Run 'design' and then 'pick {lang} <n>' first.")
    return p

def page(path: Path, title: str, rows: list[tuple[str, str, str]]):
    """rows: (label, text, audio path relative to the page)."""
    body = "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td><audio controls preload=none src='{html.escape(c)}'></audio></td></tr>"
                   for a, b, c in rows)
    path.write_text(f"<!doctype html><meta charset=utf-8><title>{title}</title><style>body{{font:16px system-ui;margin:2em}}"
                    f"td{{padding:4px 10px;border-bottom:1px solid #ddd}}</style><h1>{title}</h1><table>{body}</table>", encoding="utf-8")
    print("listen:", path)

# ---------------------------------------------------------------- commands
def cmd_design(args):
    if args.engine != "voxcpm2": sys.exit("design works with --engine voxcpm2")
    rows = []
    for lang in args.lang:
        for n in range(1, args.n + 1):
            p = OUT / "design" / lang / f"{n}.wav"
            if not p.exists() or args.force:
                wav, sr = synth(args, lang, REF_TEXT[lang], "warm, cheerful", None)
                p.parent.mkdir(parents=True, exist_ok=True); sf.write(p, level(wav), sr)
            rows.append((f"{lang} #{n}", REF_TEXT[lang], f"{lang}/{n}.wav"))
            print(lang, n, flush=True)
    page(OUT / "design" / "index.html", "Candidate voices — pick one per language", rows)
    print("Then: python tools/voice-local/make_voice.py pick <lang> <number>")

def cmd_pick(args):
    src = Path(args.what) if not args.what.isdigit() else OUT / "design" / args.lang / f"{args.what}.wav"
    if not src.exists(): sys.exit(f"not found: {src}")
    wav, sr = sf.read(src, dtype="float32", always_2d=False)
    if wav.ndim > 1: wav = wav.mean(axis=1)
    if len(wav) / sr < 5: print("warning: reference shorter than 5 s; 8-15 s of clean speech works best")
    REFS.mkdir(parents=True, exist_ok=True)
    sf.write(REFS / f"{args.lang}.wav", wav[: sr * 20], sr)
    print(f"voice for {args.lang}: {src} -> {REFS / (args.lang + '.wav')}")

SAMPLE = ["hello", "l_", "lw_", "f_", "fl_", "bw_", "wd_", "p_0", "p_1", "try", "g_evening", "g_plant", "fe_0", "fh_sad", "or_plant", "sy_", "vw_", "d_3"]

def cmd_sample(args):
    clips = all_clips(); rows = []
    for lang in args.lang:
        if args.engine == "chatterbox" and lang not in CB_LANGS: continue
        ref = ref_for(lang)
        for key in SAMPLE:
            name = next((n for n in clips[lang] if n == key or (key.endswith("_") and n.startswith(key))), None)
            if not name: continue
            text, st = clips[lang][name], style_of(name)
            p = OUT / "sample" / args.engine / lang / f"{name}.mp3"
            t0 = time.time()
            wav, sr = synth(args, lang, text, STYLES[st], ref)
            write_mp3(wav, sr, p)
            print(f"{lang} {name:16} {st:8} {time.time() - t0:4.1f}s  {text}", flush=True)
            rows.append((f"{lang} · {st} · {args.engine}", text, f"{lang}/{name}.mp3"))
            old = VOICE_DIR / lang / f"{name}.mp3"
            if old.exists(): rows.append((f"{lang} · now in the game", text, os.path.relpath(old, OUT / "sample" / args.engine)))
    page(OUT / "sample" / args.engine / "index.html", f"{args.engine}: new voice vs the game now", rows)

def cmd_all(args):
    clips = all_clips()
    for lang in args.lang:
        ref = ref_for(lang); d = VOICE_DIR / lang
        idx_path = d / "index.json"
        idx = json.load(open(idx_path, encoding="utf-8")) if idx_path.exists() else {}
        engine = args.engine if lang in CB_LANGS or args.engine == "voxcpm2" else None
        if engine is None: print(f"{lang}: skipped ({args.engine} has no {lang})"); continue
        todo = [(n, t) for n, t in clips[lang].items()
                if args.redo or idx.get(n) != f"local:{engine}|{style_of(n)}|{t}" or not (d / f"{n}.mp3").exists()]
        todo = [(n, t) for n, t in todo if idx.get(n) != "custom"]  # never overwrite parents' own recordings
        if args.only: todo = [(n, t) for n, t in todo if n.startswith(tuple(args.only))]
        print(f"{lang}: {len(clips[lang])} clips, {len(todo)} to make", flush=True)
        t0 = time.time()
        for i, (name, text) in enumerate(todo, 1):
            st = style_of(name)
            wav, sr = synth(args, lang, text, STYLES[st], ref)
            write_mp3(wav, sr, d / f"{name}.mp3")
            idx[name] = f"local:{engine}|{st}|{text}"
            if i % 10 == 0 or i == len(todo):  # save progress: the run can be stopped and resumed
                json.dump(idx, open(idx_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
                eta = (time.time() - t0) / i * (len(todo) - i)
                print(f"  {lang} {i}/{len(todo)}  ~{eta / 60:.0f} min left", flush=True)
    print("Done. Commit public/assets/voice and push the v2 branch.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engine", default="voxcpm2", choices=["voxcpm2", "chatterbox"])
    ap.add_argument("--emotion", type=float, default=1.0, help="chatterbox: multiply emotion strength (e.g. 1.3)")
    ap.add_argument("--device", default="auto", help="auto | cuda | mps | cpu")
    ap.add_argument("--cfg", type=float, default=2.0, help="guidance (higher = follows the style more)")
    ap.add_argument("--steps", type=int, default=10, help="diffusion steps (more = cleaner, slower)")
    ap.add_argument("--optimize", action="store_true", help="torch.compile (CUDA on Linux only)")
    ap.add_argument("--uz-plain", action="store_true", help="no style hint for Uzbek (if the model reads it aloud)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("design"); s.add_argument("--lang", nargs="+", default=list(LANGS)); s.add_argument("-n", type=int, default=4); s.add_argument("--force", action="store_true")
    s = sub.add_parser("pick"); s.add_argument("lang", choices=LANGS); s.add_argument("what", help="candidate number or a wav file")
    s = sub.add_parser("sample"); s.add_argument("--lang", nargs="+", default=list(LANGS))
    s = sub.add_parser("all"); s.add_argument("--lang", nargs="+", default=list(LANGS)); s.add_argument("--only", nargs="*", help="name prefixes, e.g. p_ try"); s.add_argument("--redo", action="store_true")
    args = ap.parse_args()
    if shutil.which("ffmpeg") is None: sys.exit("ffmpeg is required (see README)")
    {"design": cmd_design, "pick": cmd_pick, "sample": cmd_sample, "all": cmd_all}[args.cmd](args)

if __name__ == "__main__":
    main()
