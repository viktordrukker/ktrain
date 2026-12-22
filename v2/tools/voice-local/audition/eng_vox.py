"""VoxCPM2 (+ Anadil LoRA for Uzbek): voice from a description, then cloned with a per-clip emotion.
python eng_vox.py mama skazka"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf, torch
from huggingface_hub import snapshot_download
if not hasattr(torch.jit, "script"): torch.jit.script = lambda f: f  # gone in new torch; VoxCPM only uses it for speed
from voxcpm.core import VoxCPM
from voxcpm.model.voxcpm2 import LoRAConfig
import common
from voices import REF_TEXT, VOICES

torch.set_num_threads(4)
STYLE = {"hello": "warm, glad to see the child, quietly smiling", "ask": "gentle, curious, inviting, unhurried",
         "name": "clear, calm, friendly", "story": "calm storyteller reading a book, soft and interested",
         "serious": "calm, quiet, a little serious", "tender": "very tender, soft, loving, slow",
         "praise": "warm, proud, quietly happy", "whisper": "almost whispering, very soft, sleepy, slow"}
REFS = common.HERE / "refs"

lora = Path(snapshot_download("Anadilorg/Anadil_Uzbek_TTS", allow_patterns=["lora_config.json", "lora_weights.safetensors"]))
cfg = LoRAConfig(**json.load(open(lora / "lora_config.json", encoding="utf-8"))["lora_config"])
m = VoxCPM.from_pretrained(hf_model_id="openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu",
                           lora_config=cfg, lora_weights_path=str(lora / "lora_weights.safetensors"))
SR = m.tts_model.sample_rate

def gen(text, ref, seed):
    torch.manual_seed(seed)
    wav = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10, normalize=False,
                     max_len=min(1200, 60 + len(text) * 4), min_len=2)
    return np.asarray(wav, dtype=np.float32), SR

for name in sys.argv[1:]:
    like = name.startswith("qwen-")  # Uzbek in the voice designed for Qwen3, so one woman speaks all languages
    ref = REFS / (f"{name[5:]}.wav" if like else f"vox-{name}.wav")
    if not ref.exists():
        m.set_lora_enabled(False); REFS.mkdir(exist_ok=True)
        takes = []
        for seed in (1, 2, 3):
            wav, sr = gen(f"({VOICES[name]}){REF_TEXT}", None, seed)
            raw = common.WORK / "refs" / f"vox-{name}.{seed}.wav"; raw.parent.mkdir(parents=True, exist_ok=True)
            sf.write(raw, wav, sr)
            r = common.measure(wav=str(raw), mp3=str(raw.with_suffix(".mp3")), lang="ru", text=REF_TEXT)
            print(name, seed, r, flush=True); takes.append((r, wav, sr))
        r, wav, sr = min(takes, key=lambda t: (t[0]["cer"] > 0.05, abs((t[0]["f0"] or 0) - 190) / 20 + abs((t[0]["f0_sd"] or 0) - 3)))
        sf.write(ref, wav, sr); print("chosen", name, r, flush=True)

    def synth(text, job, seed):
        uz = job["lang"] == "uz"
        m.set_lora_enabled(uz)
        if uz: text = text.replace("ʻ", "‘").replace("ʼ", "’")
        return gen(f"({STYLE[job['emotion']]}){text}", str(ref), seed)

    if like:
        common.run(f"voxcpm2-uz-{name[5:]}", "VoxCPM2 + Anadil LoRA, cloning the Qwen3 voice", name[5:],
                   "Apache-2.0 (Uzbek LoRA: MIT)", f"Uzbek companion of qwen3-{name[5:]}: same reference voice.", ("uz",), synth)
    else:
        common.run(f"voxcpm2-{name}", "VoxCPM2 (Uzbek: Anadil LoRA)", name, "Apache-2.0 (Uzbek LoRA: MIT)",
                   "Designed voice, cloned for every clip with an emotion hint. One voice for ru, en and uz.",
                   ("ru", "en", "uz"), synth)
