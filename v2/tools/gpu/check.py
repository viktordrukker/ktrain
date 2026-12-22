"""Is this computer ready? Card, memory, ffmpeg, our own files."""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); bad = []
def say(ok, what): print(("ok   " if ok else "BAD  ") + what); bad.extend([] if ok else [what])
import torch
if "--no-gpu" not in sys.argv:
    say(torch.cuda.is_available(), f"torch {torch.__version__} sees the video card")
    if torch.cuda.is_available():
        free, total = (x / 2**30 for x in torch.cuda.mem_get_info()); say(total > 7, f"{torch.cuda.get_device_name(0)}, {total:.1f} GB")
        say(free > 6.5, f"{free:.1f} GB of video memory free now, 6.5 needed (close games, browsers and video editors)")
for t in ("ffmpeg", "ffprobe"): say(bool(shutil.which(t)), t)
if shutil.which("ffmpeg"):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    for c in ("libx264", "libmp3lame", "aac"): say(c in e, "ffmpeg can " + c)
import diffusers; say(all(hasattr(diffusers, c) for c in ("AceStepPipeline", "WanImageToVideoPipeline", "GGUFQuantizationConfig")), f"diffusers {diffusers.__version__}")
import film, music, scenes                                                              # noqa: also opens every picture the films need
for n in ("house", "daynight"):
    b = json.load(open(f"{HERE}/../../media/film/{n}/board.json", encoding="utf-8"))
    say(all(f"{n}/{s['id']}" in scenes.SHOTS and all(s.get(l) for l in ("ru", "en", "uz")) for s in b["shots"]), f"film {n}: {len(b['shots'])} shots, captions in three languages")
say(all(os.path.exists(f"{HERE}/text/{k.replace('/', '-')}.npy") for k in [*film.AI, "negative"]), "texts for the video model")
sys.exit("Not ready: " + "; ".join(bad) if bad else 0)
