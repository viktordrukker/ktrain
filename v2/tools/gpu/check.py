"""Is this computer ready? Card, memory, ffmpeg, our own files. Films that are not finished are named, but they are not an error.
  check.py --music   only what the music needs
"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ["PATH"] = os.path.join(HERE, "bin") + os.pathsep + os.environ["PATH"]; bad = []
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
    for c in ("libx264", "libvpx-vp9", "libmp3lame", "aac"): say(c in e, "ffmpeg can " + c)
import diffusers; say(all(hasattr(diffusers, c) for c in ("AceStepPipeline", "WanImageToVideoPipeline", "GGUFQuantizationConfig")), f"diffusers {diffusers.__version__}")
import music                                                                            # noqa: the music kit itself opens
if "--music" not in sys.argv:                                                           # an unfinished film never stops the music or the other films
    try:
        import film
        for n in film.films_all():
            why = film.missing(n); print(f"ok   film {n}" if not why else f"wait film {n} is skipped for now: {why}. It comes with git pull")
    except Exception as e: print(f"wait films cannot be checked yet: {e!r}. Music is not affected")
sys.exit("Not ready: " + "; ".join(bad) if bad else 0)
