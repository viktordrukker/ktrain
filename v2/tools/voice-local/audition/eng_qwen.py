"""Qwen3-TTS: design a voice with VoiceDesign, then clone it with Base so every clip has the same voice.
python eng_qwen.py design | python eng_qwen.py run mama skazka"""
import gc, json, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
import common
from voices import REF_TEXT, VOICES

torch.set_num_threads(4)
REFS = common.HERE / "refs"
LANG = {"ru": "Russian", "en": "English"}

def load(kind):
    return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", device_map="cpu", dtype=torch.float32)

def design():
    m = load("VoiceDesign"); REFS.mkdir(exist_ok=True)
    for name, instruct in VOICES.items():
        takes = []
        for seed in (1, 2, 3):
            torch.manual_seed(seed)
            wavs, sr = m.generate_voice_design(text=REF_TEXT, instruct=instruct, language="Russian", max_new_tokens=400)
            raw = common.WORK / "refs" / f"{name}.{seed}.wav"; raw.parent.mkdir(parents=True, exist_ok=True)
            sf.write(raw, wavs[0], sr)
            r = common.measure(wav=str(raw), mp3=str(raw.with_suffix(".mp3")), lang="ru", text=REF_TEXT)
            print(name, seed, r, flush=True)
            takes.append((r, wavs[0], sr))
        # accurate first, then the one closest to a warm low-mid female pitch with natural movement
        r, wav, sr = min(takes, key=lambda t: (t[0]["cer"] > 0.05, abs((t[0]["f0"] or 0) - 190) / 20 + abs((t[0]["f0_sd"] or 0) - 3)))
        sf.write(REFS / f"{name}.wav", wav, sr)
        print("chosen", name, r, flush=True)

def run(names):
    m = load("Base")
    for name in names:
        prompt = m.create_voice_clone_prompt(ref_audio=str(REFS / f"{name}.wav"), ref_text=REF_TEXT, x_vector_only_mode=False)
        def synth(text, job, seed):
            torch.manual_seed(seed)
            cap = min(2000, 60 + len(text) * 3)  # 12 frames a second: stops a runaway short clip
            wavs, sr = m.generate_voice_clone(text=text, language=LANG[job["lang"]], voice_clone_prompt=prompt, max_new_tokens=cap)
            return np.asarray(wavs[0], dtype=np.float32), sr
        common.run(f"qwen3-{name}", "Qwen3-TTS 1.7B (VoiceDesign + Base clone)", name, "Apache-2.0",
                   "Designed voice, cloned for every clip. No Uzbek. Base model takes no emotion instruction: "
                   "emotion comes only from the text.", ("ru", "en"), synth)

design() if sys.argv[1] == "design" else run(sys.argv[2:])
