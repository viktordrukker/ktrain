"""Music of ktrain v2: ACE-Step 1.5 XL turbo (MIT) through diffusers. Works on a processor or a GPU.
usage: music_make.py MODEL_DIR OUT_DIR [theme ...]   -> OUT_DIR/<theme>-<n>.wav (raw, 48 kHz)
"""
import sys, os, time, torch, soundfile as sf
from diffusers import AceStepPipeline

SOFT = ("Purely instrumental, no vocals, no drums, no percussion, no bass drop. Soft attacks, narrow dynamics, "
        "warm analog tone, gentle and unobtrusive, steady from start to end, close intimate recording.")
A = "Quiet children's picture-book music. "
T = {  # theme: seconds, bpm, key, lyric tag, prompts
 "path": (125, 70, "F major", [
   A + "A light morning walk: soft felt piano plays a simple warm melody, a kalimba answers with a few notes, quiet sustained strings underneath. Bright but calm.",
   A + "Walking through a sunny meadow: gentle harp arpeggios, soft felt piano, a little wooden kalimba, airy strings far behind. Peaceful and hopeful."]),
 "focus": (125, 60, "C major", [
   "Very sparse ambient background for concentration: single soft felt piano notes with long pauses, a warm low string pad, almost nothing happens. Minimal, slow, transparent.",
   "Minimal ambient music for thinking: slow warm pad, rare soft kalimba notes with long decay and much silence between them. No melody to follow, very quiet."]),
 "valley": (125, 72, "G major", [
   A + "A child builds her own little valley: soft kalimba pattern, nylon harp, felt piano, warm quiet strings. A little livelier, playful but calm, cosy.",
   A + "A cosy garden in the afternoon: warm marimba-like kalimba and harp play a gentle rounded pattern, felt piano melody, quiet cello."]),
 "film": (125, 66, "D major", [
   "Gentle storybook film score: soft felt piano, quiet strings, harp. Curious and tender, slowly unfolding, hand-drawn animation about how things work.",
   "Tender animated film underscore: warm string ensemble playing softly, felt piano motif, a few harp notes. Sense of quiet wonder."]),
 "evening": (125, 60, "E-flat major", [
   "Lullaby for falling asleep: very soft felt piano, slow harp, warm low strings. Slow, tender, darker tone, very quiet.",
   "Bedtime lullaby: soft kalimba music-box melody played slowly, warm string pad, tender and sleepy, dark mellow tone."]),
 "night": (125, 62, "A minor", [
   "A quiet town at night with paper lanterns: soft felt piano, slow harp, warm dark string pad, a few kalimba notes like small lights. Cosy, safe, a little mysterious, never sad.",
   "Night walk under lanterns: mellow kalimba and harp over a deep warm pad, slow felt piano chords. Calm, safe, dreamy."]),
}

def main():
    model, out, names = sys.argv[1], sys.argv[2], sys.argv[3:] or list(T)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    pipe = AceStepPipeline.from_pretrained(model, torch_dtype=torch.bfloat16)
    pipe.vae.to(torch.float32); decode = pipe.vae.decode
    pipe.vae.decode = lambda z, *a, **k: decode(z.float(), *a, **k)   # the decoder sounds cleaner in float32
    pipe.enable_model_cpu_offload() if dev == "cuda" else pipe
    pipe.vae.enable_tiling()
    os.makedirs(out, exist_ok=True)
    for name in names:
        sec, bpm, key, prompts = T[name]
        for i in range(5):
            f = f"{out}/{name}-{i+1}.wav"
            if os.path.exists(f): continue
            t = time.time()
            with torch.inference_mode():
                a = pipe(prompt=prompts[i % 2] + " " + SOFT, lyrics="[Instrumental]", audio_duration=float(os.environ.get("SEC", sec)),
                         bpm=bpm, keyscale=key, timesignature="4", num_inference_steps=8,
                         generator=torch.Generator("cpu").manual_seed(100 + i * 17)).audios[0]
            sf.write(f + ".tmp", a.T.float().cpu().numpy(), pipe.sample_rate, format="WAV", subtype="PCM_24"); os.rename(f + ".tmp", f)
            print(f"done {name}-{i+1} {time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    main()
