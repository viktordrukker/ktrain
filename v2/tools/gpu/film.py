"""The films of ktrain v2: picture -> moving clip -> film. Stop it at any time and run it again: ready clips are kept.
  python film.py                      every new or changed film
  python film.py house                one film
  python film.py --reject house/tilt  this shot came out crooked: use the honest camera and layer motion instead
  python film.py --retry house/tilt   try the shot once more with other seeds
  python film.py --no-ai              everything by camera and layers, no video card needed
  python film.py --music              puts media/music/film.mp3 under the film; without it the film has no sound track
  python film.py --boards             only the story boards, v2/media/film/<film>/board.webp
  python film.py --dry-run            as --no-ai, but small, fast and into ./work-dry
A clip accepted in ai_shots.json ("film" and "accepted") is always taken instead of the layers.
Building steps and the turning ball are always drawn by scenes.py: there the order and the direction must be exact.
"""
import argparse, glob, json, math, os, shutil, subprocess, sys, time, traceback
import hashlib
import numpy as np
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ["PATH"] = os.path.join(HERE, "bin") + os.pathsep + os.environ["PATH"]
import scenes
DEST = os.path.abspath(f"{HERE}/../../media/film")
FPS, W, H, XF = 24, 1280, 720, .5
WAN, GGUF = "Wan-AI/Wan2.2-TI2V-5B-Diffusers", ("QuantStack/Wan2.2-TI2V-5B-GGUF", "Wan2.2-TI2V-5B-Q5_K_M.gguf")
AI = scenes.AI                                                                                # what may move; anything that carries the meaning stays still
NEG = "flicker, flashing, fast motion, camera shake, zoom, morphing, extra fingers, extra limbs, deformed hands, deformed face, text, subtitles, watermark, photorealistic, 3d render, blurry, low quality"

def run(cmd): subprocess.run([str(c) for c in cmd], check=True)

def write(frames, f, fps=FPS, size=(W, H)):
    """frames -> nearly lossless mp4 (whole file or nothing)"""
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", f + ".tmp.mp4"], stdin=subprocess.PIPE)
    for im in frames: p.stdin.write(np.asarray(im.convert("RGB").resize(size, Image.LANCZOS) if im.size != size else im.convert("RGB")).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(f + ".tmp.mp4", f)

def read(f, w=320, h=180):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, "uint8").reshape(-1, h, w, 3)

def judge(f, still):
    """cheap checks for a crooked clip. They catch flicker, melting and drifting; hands and faces are for the eyes (sheet.webp)"""
    v = read(f).astype("float32"); s = np.asarray(still.convert("RGB").resize((320, 180), Image.LANCZOS), "float32"); g = v.mean(3); d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    lap = lambda a: float(np.abs(4 * a[1:-1, 1:-1] - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:]).mean())
    m = dict(start=float(np.abs(v[0] - s).mean()), change=float(np.abs(v[-1] - v[0]).mean()), jump=float(d.max() / (np.median(d) + .15)), fast=float(np.median(d)),
             light=float(np.ptp(g.mean((1, 2)))), sharp=lap(g[-1]) / (lap(g[0]) + 1e-6))
    bad = [k for k, x in (("start differs", m["start"] > 9), ("drifts away", m["change"] > 20), ("jumps", m["jump"] > 7), ("too fast", m["fast"] > 3.2), ("light changes", m["light"] > 14),
                          ("melts", not .72 < m["sharp"] < 1.45), ("frozen", m["change"] < .4)) if x]
    return {k: round(x, 2) for k, x in m.items()}, bad

class Wan:
    """Wan 2.2 TI2V 5B (Apache 2.0), 5-bit, 8 GB of video memory. The texts are encoded beforehand in ./text, so the 11 GB text encoder is not downloaded."""
    def __init__(s, size=(1280, 704), frames=121, steps=30, dtype=None):
        import torch; from huggingface_hub import hf_hub_download, snapshot_download
        from diffusers import AutoencoderKLWan, GGUFQuantizationConfig, WanImageToVideoPipeline, WanTransformer3DModel, UniPCMultistepScheduler
        s.t, s.size, s.frames, s.steps = torch, size, frames, steps; cuda = torch.cuda.is_available(); s.dtype = dtype or (torch.float16 if cuda else torch.float32)
        base = snapshot_download(WAN, local_dir=f"{HERE}/models/wan", allow_patterns=["transformer/config.json", "scheduler/*", "vae/*", "model_index.json"])
        gg = hf_hub_download(*GGUF, local_dir=f"{HERE}/models/wan-gguf")
        tr = WanTransformer3DModel.from_single_file(gg, config=base, subfolder="transformer", quantization_config=GGUFQuantizationConfig(compute_dtype=s.dtype), torch_dtype=s.dtype)
        vae = AutoencoderKLWan.from_pretrained(base, subfolder="vae", torch_dtype=torch.float32)
        s.p = WanImageToVideoPipeline(tokenizer=None, text_encoder=None, image_encoder=None, image_processor=None, transformer=tr, vae=vae, scheduler=UniPCMultistepScheduler.from_pretrained(base, subfolder="scheduler"), expand_timesteps=True)
        if cuda: s.p.enable_model_cpu_offload()
        vae.enable_tiling()
    def text(s, name):
        a = s.t.from_numpy(np.load(f"{HERE}/text/{name}.npy").astype("float32")); return s.t.nn.functional.pad(a, (0, 0, 0, 512 - len(a)))[None].to(s.dtype)
    def clip(s, still, name, seed, f):
        im = still.convert("RGB").resize(s.size, Image.LANCZOS)
        with s.t.inference_mode():
            v = s.p(image=im, prompt_embeds=s.text(name.replace("/", "-")), negative_prompt_embeds=s.text("negative"), height=s.size[1], width=s.size[0], num_frames=s.frames,
                    num_inference_steps=s.steps, guidance_scale=4.0, generator=s.t.Generator("cpu").manual_seed(seed), output_type="np").frames[0]
        write((Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")) for x in v), f)

def webm(f):
    """the same film as VP9 beside the mp4, under 3 MB, silent: a spare for browsers without h264"""
    out = f[:-4] + ".webm"; sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout); kbps = int(min(800, 2.7 * 8000 / sec)); log = out + ".pass"
    base = ["ffmpeg", "-y", "-v", "error", "-i", f, "-an", "-c:v", "libvpx-vp9", "-b:v", f"{kbps}k", "-maxrate", f"{kbps*2}k", "-bufsize", f"{kbps*4}k", "-pix_fmt", "yuv420p", "-g", 120, "-row-mt", 1, "-tile-columns", 2, "-threads", 4, "-passlogfile", log]
    run(base + ["-pass", 1, "-deadline", "good", "-cpu-used", 4, "-f", "null", os.devnull]); run(base + ["-pass", 2, "-deadline", "good", "-cpu-used", 2, "-f", "webm", out + ".tmp"])
    [os.remove(x) for x in glob.glob(log + "*")]; os.replace(out + ".tmp", out); mb = os.path.getsize(out) / 1e6; print(f"  {out}: {mb:.2f} MB", flush=True); return mb < 3

def sheet(files, f, cols=4):
    """six moments of every shot on one picture, to be looked at by a person or by Claude"""
    rows = []
    for x in files:
        v = read(x, 426, 240); rows.append(np.hstack([v[int(i)] for i in np.linspace(0, len(v) - 1, 6)]))
    Image.fromarray(np.vstack(rows)).save(f, quality=86)

def board(n):
    """the story board: every shot at two thirds of its time"""
    S = json.load(open(f"{DEST}/{n}/board.json", encoding="utf-8"))["shots"]; c = 4 if len(S) > 6 else 3; im = Image.new("RGB", (c * 484 + 4, -(-len(S) // c) * 274 + 4), "#fcfaf2")
    for i, s in enumerate(S): im.paste(scenes.SHOTS[f"{n}/{s['id']}"](s["sec"] * .68).convert("RGB").resize((480, 270), Image.LANCZOS), (4 + i % c * 484, 4 + i // c * 274))
    im.save(f"{DEST}/{n}/board.webp", quality=84); print(f"{DEST}/{n}/board.webp")

def accepted():
    """clips of the video model that a person has accepted: in ai_shots.json a shot has "film": "house/tilt" and "accepted": "house-tilt-try0.mp4" (a file in media/clips)"""
    o = {s["film"]: f"{DEST}/../clips/{s['accepted']}" for s in json.load(open(f"{HERE}/ai_shots.json", encoding="utf-8"))["shots"] if s.get("film") and s.get("accepted")}; return {k: os.path.abspath(f) for k, f in o.items() if os.path.exists(f)}

def film(name, a, work, dest, wan):
    b = json.load(open(f"{DEST}/{name}/board.json", encoding="utf-8")); os.makedirs(work, exist_ok=True); os.makedirs(dest, exist_ok=True)
    note_f = f"{work}/clips.json"; note = json.load(open(note_f)) if os.path.exists(note_f) else {}
    dry = a.dry_run; size = (640, 360) if dry else (W, H); used = []; S = b["shots"]
    for n, sh in enumerate(S):
        k = f"{name}/{sh['id']}"; sec = sh["sec"] + (XF if n < len(S) - 1 else 0); N = round(sec * FPS); draw = scenes.SHOTS[k]
        plain = f"{work}/{sh['id']}-plain.mp4"; best = accepted().get(k)
        if best is None and k in AI and wan is not None:
            r = note.setdefault(k, dict(tries={}))
            if k in a.reject: r["rejected"] = True
            if k in a.retry: r["rejected"] = False; r["skip"] = list(r["tries"])
            if not r.get("rejected"):
                first = len(r.get("skip", [])); still = draw(0.0)
                for seed in range(first, first + 2):                                     # two tries, then honest camera motion
                    f = f"{work}/{sh['id']}-ai{seed}.mp4"
                    try:
                        if not os.path.exists(f):
                            t = time.time(); (wan if isinstance(wan, Wan) else wan()).clip(still, k, 11 + seed, f); print(f"  clip {k} #{seed}: {(time.time()-t)/60:.1f} min", flush=True)
                        m, bad = judge(f, still); r["tries"][str(seed)] = dict(m, bad=bad); print(f"  {k} #{seed}: {m} {'BAD: ' + ', '.join(bad) if bad else 'ok'}")
                        json.dump(note, open(note_f, "w"), indent=1)
                        if not bad: best = f; break
                    except Exception: traceback.print_exc(); print(f"  !! {k} #{seed} failed, going on")
        if best is None:
            if not os.path.exists(plain): rate = 3 if dry else FPS; write((draw(i / rate) for i in range(max(2, round(sec * rate)))), plain, fps=rate, size=size)   # a dry run draws only three pictures a second
            best = plain
        note.setdefault(k, dict(tries={}))["used"] = os.path.basename(best); used.append((best, sec)); print(f"  {k}: {os.path.basename(best)}", flush=True)
    json.dump(note, open(note_f, "w"), indent=1)
    # montage: half-second dissolves, music quietly under it, soft start and end
    total = sum(s["sec"] for s in S); inp, fl, last, at = [], [], "v0", 0.
    for i, (f, sec) in enumerate(used):
        inp += ["-i", f]; fl.append(f"[{i}:v]fps={FPS},scale={size[0]}:{size[1]}:flags=lanczos:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]},setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=2,trim=duration={sec},setpts=PTS-STARTPTS,settb=1/{FPS}[v{i}]")
        if i: at += S[i - 1]["sec"]; fl.append(f"[{last}][v{i}]xfade=transition=fade:duration={XF}:offset={at:.3f}[x{i}]"); last = f"x{i}"
    fl.append(f"[{last}]fade=t=in:d=0.6:color=white,fade=t=out:st={total-.8:.2f}:d=0.8:color=white[v]")
    mus = music() if a.music else None                                         # the game plays its own music, so the films are silent
    if mus: inp += ["-stream_loop", "-1", "-i", mus]; fl.append(f"[{len(used)}:a]atrim=duration={total},volume=-3dB,afade=t=in:d=1.2,afade=t=out:st={total-2.2:.2f}:d=2.2[a]"); sound = ["-map", "[a]", "-c:a", "aac", "-b:a", "96k", "-ar", 48000]
    kbps = int(min(1000, 3.7 * 8000 / total - (100 if mus else 0))); out = f"{work}/film.mp4"
    base = ["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fl), "-map", "[v]", *(sound if mus else ["-an"]), "-t", total, "-r", FPS]
    run(base + ["-c:v", "libx264", "-preset", "slow", "-crf", 19, "-maxrate", f"{kbps}k", "-bufsize", f"{kbps*2}k", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out); spare = webm(out)
    scenes.SHOTS[f"{name}/{scenes.POSTER[name]}"](99).convert("RGB").save(f"{work}/poster.webp", quality=86); sheet([f for f, _ in used], f"{work}/sheet.webp")
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out], capture_output=True, text=True, check=True).stdout); v = next(s for s in pr["streams"] if s["codec_type"] == "video"); mb = os.path.getsize(out) / 1e6
    ok = spare and v["codec_name"] == "h264" and (v["width"], v["height"]) == size and v["r_frame_rate"] == "24/1" and mb < 4 and len(pr['streams']) == (2 if mus else 1) and abs(float(pr["format"]["duration"]) - total) < .2
    if ok: [shutil.copyfile(f"{work}/{f}", f"{dest}/{f}") for f in ("film.mp4", "film.webm", "poster.webp")]                  # the game folder gets only a finished film, all files at once
    print(f"{'ready' if ok else '!! CHECK'}: {out}  {v['width']}x{v['height']} {v['r_frame_rate']} {float(pr['format']['duration']):.1f} s, {mb:.2f} MB; look at {work}/sheet.webp\n", flush=True); return ok

def music(): m = os.path.abspath(f"{HERE}/../../media/music/film.mp3"); return m if os.path.exists(m) else None

def times(n):
    """writes into board.json when each shot begins in the ready film: the middle of the dissolve, from there on the new picture is the stronger one"""
    f = f"{DEST}/{n}/board.json"; b = json.load(open(f, encoding="utf-8")); t = 0
    for i, s in enumerate(b["shots"]): s["at"] = round(t + (XF / 2 if i else 0), 2); t += s["sec"]
    b["sec"] = t; x = json.dumps(b, ensure_ascii=False, indent=2)
    if x != open(f, encoding="utf-8").read(): open(f, "w", encoding="utf-8", newline="\n").write(x)

def films_all():
    """every film that has a board and shots, in the order of the list in films.txt"""
    o = [x.strip() for x in open(f"{HERE}/films.txt", encoding="utf-8") if x.strip()]; return [n for n in o if os.path.exists(f"{DEST}/{n}/board.json")]

def missing(n):
    """what a film still lacks, or an empty string"""
    b = json.load(open(f"{DEST}/{n}/board.json", encoding="utf-8")); ids = [f"{n}/{s['id']}" for s in b["shots"]]
    if not all(s.get(l) for s in b["shots"] for l in ("ru", "en", "uz")): return "captions"
    if not set(ids) <= set(scenes.SHOTS): return "shots"
    try:
        for k in ids: scenes.SHOTS[k](1.0)
    except FileNotFoundError as e: return "picture " + os.path.basename(str(e.filename))
    t = [k for k in ids if k in AI and not os.path.exists(f"{HERE}/text/{k.replace('/', '-')}.npy")]; return "texts for the video model" if t else ""

def signature(n):
    """changes when the board, the pictures, the code of the shots or the music change"""
    h = hashlib.md5()
    for f in [f"{DEST}/{n}/board.json", *sorted(glob.glob(f"{DEST}/{n}/parts/*")), f"{HERE}/scenes.py", f"{HERE}/globe.py", f"{HERE}/kit.py", f"{HERE}/rig.py", f"{HERE}/alive.py", f"{HERE}/puppets.py", *glob.glob(f"{HERE}/shots_{n.replace('-', '_')}.py")]:
        if os.path.exists(f): h.update(open(f, "rb").read().replace(b"\r\n", b"\n"))
    for k, f in sorted(accepted().items()):
        if k.startswith(n + "/"): h.update(k.encode() + open(f, "rb").read())
    return h.hexdigest()

def awake():
    """Windows must not fall asleep while this program runs; the setting ends with the program"""
    if os.name == "nt": __import__("ctypes").windll.kernel32.SetThreadExecutionState(0x80000001)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("films", nargs="*")
    ap.add_argument("--no-ai", action="store_true"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--reject", nargs="*", default=[]); ap.add_argument("--retry", nargs="*", default=[])
    ap.add_argument("--boards", action="store_true"); ap.add_argument("--music", action="store_true"); a = ap.parse_args(); awake(); films = a.films or list(dict.fromkeys(x.split("/")[0] for x in a.reject + a.retry)) or films_all(); assert not set(a.reject + a.retry) - set(AI), f"these shots are animated by the model: {list(AI)}"
    if a.boards: [board(n) for n in films if not missing(n) or missing(n).startswith("texts")]; return
    box = []
    def wan():
        if not box: box.append(Wan())
        return box[0]
    ok = True; asked = bool(a.films or a.reject or a.retry)
    for n in films:
        why = missing(n)
        if why and not ((a.no_ai or a.dry_run) and why.startswith("texts")): print(f"-- {n}: skipped, not ready: {why}"); continue
        times(n)
        w = f"{HERE}/{'work-dry' if a.dry_run else 'work'}/film/{n}"; d = f"{HERE}/work-dry/media/film/{n}" if a.dry_run else f"{DEST}/{n}"; mark = f"{w}/done.txt"; sig = signature(n) + ("-no-ai" if a.no_ai else "") + ("-music" if a.music and music() else "")
        old = open(mark).read() if os.path.exists(mark) else ""
        if old == sig and os.path.exists(f"{d}/film.mp4") and not asked: print(f"-- {n}: already done"); continue
        if old != sig:                                                                    # layers are drawn again, clips of the model are kept
            for x in glob.glob(f"{w}/*-plain.mp4"): os.remove(x)
        try: good = film(n, a, w, d, None if a.no_ai or a.dry_run else wan)
        except Exception: traceback.print_exc(); print(f"!! {n} failed, going on with the next film"); good = False
        if good: open(mark, "w").write(sig)
        ok &= good
    sys.exit(0 if ok else 1)
if __name__ == "__main__": main()
