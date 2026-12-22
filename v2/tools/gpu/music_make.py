"""Music of ktrain v2: ACE-Step 1.5 XL turbo (MIT) through diffusers. Works on a processor or a GPU.
"""
import os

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

def load(model):
    """8 GB of video memory: the 8.3 GB transformer visits the card block by block, everything else goes there whole"""
    import torch; from diffusers import AceStepPipeline
    cuda = torch.cuda.is_available(); pipe = AceStepPipeline.from_pretrained(model, torch_dtype=torch.bfloat16)
    if cuda:
        pipe.text_encoder.to("cuda"); pipe.condition_encoder.to("cuda")
        pipe.transformer.enable_group_offload(onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=4)
    pipe.vae.to("cuda" if cuda else "cpu", torch.float32); decode = pipe.vae.decode
    pipe.vae.decode = lambda z, *a, **k: decode(z.float(), *a, **k)   # the decoder sounds cleaner in float32
    pipe.vae.enable_tiling(); return pipe

def make(pipe, name, i, f, sec=None):
    import torch, soundfile as sf
    s, bpm, key, prompts = T[name]
    with torch.inference_mode():
        a = pipe(prompt=prompts[i % 2] + " " + SOFT, lyrics="[Instrumental]", audio_duration=float(sec or s), bpm=bpm, keyscale=key, timesignature="4",
                 num_inference_steps=8, generator=torch.Generator("cpu").manual_seed(100 + i * 17)).audios[0]
    sf.write(f + ".tmp", a.T.float().cpu().numpy(), pipe.sample_rate, format="WAV", subtype="PCM_24"); os.replace(f + ".tmp", f)

def fake(name, i, f, sec=None):
    """dry run: slow soft tones instead of the model, enough to test the loop, the measurements and the choice"""
    import numpy as np, soundfile as sf
    s, bpm, *_ = T[name]; s = sec or s; sr = 48000; t = np.arange(int(s * sr)) / sr; b = 120 / bpm; y = np.zeros(len(t))
    for k in range(int(s / b)):
        a = int(k * b * sr); u = np.arange(min(3 * sr, len(t) - a)) / sr; h = 220 * 2 ** ([0, 4, 7, 12, 9, 7, 4, 2][k % 8] / 12)
        y[a:a + len(u)] += np.sin(2 * np.pi * h * u) * np.exp(-u * 1.6) * np.clip(u / .03, 0, 1)
    sf.write(f, np.c_[y, y] * .2 + np.random.default_rng(i).normal(0, 1e-4, (len(y), 2)), sr, subtype="PCM_24")
