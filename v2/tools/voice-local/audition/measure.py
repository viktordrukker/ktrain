"""Worker (run with the faster-whisper venv): one JSON request per stdin line, one JSON answer per line.
Request {wav, mp3, lang, text, carrier}: trims, levels to -20 dBFS, writes the mp3, then measures that mp3."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel

V2 = Path(__file__).resolve().parents[3]
content = json.load(open(os.environ.get("CONTENT_JSON") or V2 / "src" / "data" / "content.json", encoding="utf-8"))
NUM = {}
for lang, L in content["languages"].items():
    d = NUM[lang] = {i: w for i, w in enumerate(L["numbers"])}
    d.update({30 + i * 10: w for i, w in enumerate(L["tens"])})
model = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)

# Uzbek gets a second opinion from a Whisper fine-tuned on Uzbek (MIT): the general model knows Uzbek poorly
_uz = None
def uz_model():
    global _uz
    if _uz is None:
        _uz = WhisperModel("hostmepanda/whisper-large-v3-turbo-uzbek-ct2", device="cpu", compute_type="int8", cpu_threads=4)
    return _uz

def hear(m, y, lang):
    segs, _ = m.transcribe(y, language=lang, beam_size=5, condition_on_previous_text=False)
    return " ".join(s.text for s in segs).strip()

# whisper often writes Uzbek speech in Cyrillic or Azeri/Turkish letters: compare sounds, not alphabets
UZ = str.maketrans({**dict(zip("абвгдежзийклмнопрстуфхэыәқғҳўңөүі", ["a","b","v","g","d","e","j","z","i","y","k","l","m","n","o","p","r","s","t","u","f","x","e","i","a","q","g","h","o","ng","o","u","i"])),
                    "ё": "yo", "ц": "s", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "", "ь": "", "ю": "yu", "я": "ya",
                    "ə": "a", "ş": "sh", "š": "sh", "ç": "ch", "ğ": "g", "ı": "i", "é": "e", "á": "a", "ü": "u", "ö": "o"})

def norm(s, lang):
    if lang == "uz": s = s.lower().translate(UZ)
    s = re.sub(r"\d+", lambda m: NUM[lang].get(int(m[0]), m[0]), s).lower().replace("ё", "е")
    s = re.sub("[ʻʼ‘’'`]", "", s)
    return " ".join(re.sub(r"[^\w]+", " ", s).split())

def marks_lost(text, heard):
    """How many of the Uzbek letters oʻ and gʻ in the text the Uzbek recogniser did not write (0..1)."""
    a, b = (re.sub("[ʻʼ‘’'`]", "'", s.lower()) for s in (text, heard))
    want = sum(a.count(x) for x in ("o'", "g'"))
    return sum(max(a.count(x) - b.count(x), 0) for x in ("o'", "g'")) / want if want else 0.0

def cer(ref, hyp):
    prev = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        cur = [i]
        for j, b in enumerate(hyp, 1): cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (a != b)))
        prev = cur
    return prev[-1] / max(len(ref), 1)

def last_segment(wav, sr):
    """The part after the last real pause (cuts the target out of a carrier phrase)."""
    iv = librosa.effects.split(wav, top_db=35, frame_length=1024, hop_length=256)
    for i in range(len(iv) - 1, 0, -1):
        if iv[i][0] - iv[i - 1][1] > 0.25 * sr: return wav[max(iv[i][0] - int(0.05 * sr), 0):]
    return None

def finish(wav, sr):
    iv = librosa.effects.split(wav, top_db=42, frame_length=1024, hop_length=256)
    if not len(iv): return wav
    wav = wav[max(iv[0][0] - int(0.06 * sr), 0): iv[-1][1] + int(0.15 * sr)].copy()
    fade = min(int(0.01 * sr), len(wav) // 2)
    wav[:fade] *= np.linspace(0, 1, fade); wav[-fade:] *= np.linspace(1, 0, fade)
    a = np.abs(wav); voiced = wav[a > a.max() * 0.05]
    wav *= 0.1 / max(float(np.sqrt(np.mean(voiced ** 2))), 1e-4)
    peak = float(np.abs(wav).max())
    return wav * (0.89 / peak) if peak > 0.89 else wav

def handle(q):
    wav, sr = sf.read(q["wav"], dtype="float32")
    if wav.ndim > 1: wav = wav.mean(axis=1)
    if q.get("carrier"):
        wav = last_segment(wav, sr)
        if wav is None: return {"cer": 9.0, "heard": "(no pause to cut at)", "f0": None, "f0_sd": None, "dur": 0}
    wav = finish(wav, sr)
    Path(q["mp3"]).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        sf.write(t.name, wav, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-ac", "1", "-ar", "24000", "-b:a", "64k", q["mp3"]], check=True)
    y, _ = librosa.load(q["mp3"], sr=16000)
    heard = hear(model, y, q["lang"])
    heard2 = hear(uz_model(), y, "uz") if q["lang"] == "uz" else None
    # "alts": other spellings of the same sound (a letter's name may be written as the bare letter)
    c = min(cer(norm(t, q["lang"]), norm(h, q["lang"])) for t in [q["text"], *q.get("alts", [])] for h in (heard, heard2) if h is not None)
    f0, voiced, _ = librosa.pyin(y, fmin=80, fmax=500, sr=16000, frame_length=1024)
    f0 = f0[voiced & ~np.isnan(f0)]
    med = float(np.median(f0)) if len(f0) else None
    sd = float(np.std(12 * np.log2(f0 / med))) if med else None
    dur = len(y) / 16000
    # a transcript can be right while the clip drags on with noise, which whisper silently drops
    if dur > 2.5 + 0.14 * len(q["text"]): c += 0.5
    return {"cer": round(c, 3), "heard": heard, "heard2": heard2, "lost": round(marks_lost(q["text"], heard2), 2) if heard2 is not None else 0.0, "f0": med and round(med, 1), "f0_sd": sd and round(sd, 2), "dur": round(dur, 2)}

for line in sys.stdin:
    print(json.dumps(handle(json.loads(line)), ensure_ascii=False), flush=True)
