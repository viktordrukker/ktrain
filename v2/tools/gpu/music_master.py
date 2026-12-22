"""Raw takes -> seamless, quiet, soft loops, with measurements.
Loop: the end of the loop is blended into the sound that comes just before its start, so the wrap is one continuous wave.
"""
import sys, json, glob, os, subprocess, warnings
import numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
from scipy import signal
warnings.filterwarnings("ignore")
SR, XF, LUFS, PEAK = 48000, 3.0, -23.0, -4.0

def find_loop(x):
    """start and end (samples) where the 3 s before each sound most alike; 82..112 s apart"""
    y = librosa.resample(x.mean(1), orig_sr=SR, target_sr=16000); hop = 512; fps = 16000 / hop
    c = librosa.feature.chroma_cqt(y=y, sr=16000, hop_length=hop)
    m = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=16000, hop_length=hop, n_mels=40), top_db=60)
    n = min(c.shape[1], m.shape[1]); c, m = c[:, :n], m[:, :n]
    m = (m - m.mean()) / m.std()
    F = np.vstack([c / (np.linalg.norm(c, axis=0) + 1e-6) * 3, m / 3])
    w = int(XF * fps); best = (1e9, 0, 0)
    for s in range(int(5 * fps), int(26 * fps), 3):
        A = F[:, s - w:s]
        for e in range(s + int(82 * fps), min(n - int(9 * fps), s + int(112 * fps)), 3):  # last 9 s: the model likes to finish the piece there
            d = np.mean((A - F[:, e - w:e]) ** 2)
            if d < best[0]: best = (d, s, e)
    d, s, e = best; s, e = int(s / fps * SR), int(e / fps * SR); k = int(XF * SR)
    a = x[s - k:s].mean(1); r = int(.05 * SR); b = x[e - k - r:e + r].mean(1)   # line the waves up inside +-50 ms
    cc = signal.correlate(b, a, "valid"); en = np.sqrt(np.convolve(b ** 2, np.ones(k), "valid") * np.sum(a ** 2)) + 1e-9
    lag = int(np.argmax(cc / en)); return s, e + lag - r, float((cc / en)[lag]), float(d)

def loop(x):
    s, e, rho, d = find_loop(x); k = int(XF * SR); t = np.linspace(0, 1, k)[:, None]
    o = x[s:e].copy(); r = max(rho, 0)
    fi, fo = np.sin(t * np.pi / 2), np.cos(t * np.pi / 2); norm = np.sqrt(fi**2 + fo**2 + 2 * r * fi * fo)
    o[-k:] = (o[-k:] * fo + x[s - k:s] * fi) / norm
    return o, rho, d

def calm_attacks(y, keep=.3):
    """clicks and knocks are vertical lines in the spectrogram: they stay at a third, the sounding notes are not touched"""
    out = np.zeros_like(y)
    for c in range(y.shape[1]):
        S = librosa.stft(y[:, c], n_fft=2048, hop_length=512); _, P = librosa.decompose.hpss(S, mask=True, kernel_size=(31, 31))
        out[:, c] = librosa.istft(S * (1 - P * (1 - keep)), hop_length=512, n_fft=2048, length=len(y))
    return out

def soften(o):
    """filter, slow levelling and a soft limiter, computed with 12 s of the neighbouring turns on both sides so the seam stays clean"""
    n = len(o); q0 = 12 * SR; y = np.vstack([o[-q0:], o, o[:q0]])
    y = signal.sosfilt(signal.butter(2, 7000, "low", fs=SR, output="sos"), y, axis=0)
    y = signal.sosfilt(signal.butter(2, 45, "high", fs=SR, output="sos"), y, axis=0)
    y = calm_attacks(y); mono = np.sqrt((y ** 2).mean(1)); g = SR // 100
    env = np.sqrt((mono[:len(mono) // g * g].reshape(-1, g) ** 2).mean(1)) + 1e-6
    slow = np.convolve(env, np.hanning(400) / np.hanning(400).sum(), "same"); ref = np.median(slow)
    gain = (ref / np.maximum(slow, ref * .25)) ** .5                              # half of the slow swells
    pk = np.maximum.reduce([np.roll(env, i) for i in range(-3, 4)]); q = pk / (slow + 1e-6)
    att = np.where(q > 1.8, (1.8 / q) ** .5, 1); att = np.convolve(att, np.hanning(15) / np.hanning(15).sum(), "same")  # round the attacks
    G = np.interp(np.arange(len(y)), np.arange(len(gain)) * g + g / 2, gain * att)[:, None]; y = y * G
    y *= 10 ** ((LUFS - pyln.Meter(SR).integrated_loudness(y[q0:q0 + n])) / 20)
    lim = 10 ** (PEAK / 20); y = np.where(np.abs(y) > lim * .7, np.sign(y) * (lim * .7 + lim * .3 * np.tanh((np.abs(y) - lim * .7) / (lim * .3))), y)
    return y[q0:q0 + n]

def measure(f, tagger):
    x, sr = librosa.load(f, sr=SR, mono=False); x = np.atleast_2d(x).T; m = x.mean(1)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    num = lambda k: float(r.split(k)[1].split()[0])
    S = np.abs(librosa.stft(m, n_fft=2048, hop_length=512)); fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    P = S ** 2; mel = librosa.power_to_db(librosa.feature.melspectrogram(S=P, sr=SR, n_mels=64), ref=np.max, top_db=60)
    flux = np.maximum(np.diff(mel, axis=1), 0).mean(0); fps = SR / 512
    on = librosa.onset.onset_detect(onset_envelope=np.r_[0, flux], sr=SR, hop_length=512, delta=.12, wait=8)
    H, Pe = librosa.decompose.hpss(S)
    w = np.r_[m[-6 * SR:], m[:6 * SR]]; ws = np.abs(librosa.stft(w, n_fft=2048, hop_length=512)) ** 2   # the wrap, as a player would play it
    wm = librosa.power_to_db(librosa.feature.melspectrogram(S=ws, sr=SR, n_mels=64), ref=np.max(librosa.feature.melspectrogram(S=P, sr=SR, n_mels=64)), top_db=60)
    wf = np.maximum(np.diff(wm, axis=1), 0).mean(0); c = len(wf) // 2; lv = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
    env = np.array([lv(m[i:i + 3 * SR]) for i in range(0, len(m) - 3 * SR, SR)])
    out = dict(sec=round(len(m) / SR, 1), kb=os.path.getsize(f) // 1024, lufs=num("I:"), lra=num("LRA:"), peak=num("Peak:"),
        centroid=int((P.sum(1) @ fr) / P.sum()), hf8k_db=round(10 * np.log10(P[fr > 8000].sum() / P.sum() + 1e-12), 1),
        onsets_per_s=round(len(on) / len(m) * SR, 2), attack_p99=round(float(np.percentile(flux, 99)), 2), attack_max=round(float(flux.max()), 2),
        perc=round(float((Pe ** 2).sum() / P.sum()), 3), seam_flux_pct=int((flux < wf[c - 3:c + 4].max()).mean() * 100),
        seam_step_db=round(lv(m[:SR]) - lv(m[-SR:]), 1), jump=round(float(abs(m[0] - m[-1]) / (np.percentile(np.abs(np.diff(m)), 99.9) + 1e-9)), 2),
        quiet_gap_db=round(float(env.min() - np.median(env)), 1), swell_db=round(float(env.max() - np.median(env)), 1))
    out.update(tagger(librosa.resample(m, orig_sr=SR, target_sr=16000))); return out

def save(f, d):
    """whole or not at all: the laptop may fall asleep in the middle"""
    with open(f + ".tmp", "w", encoding="utf-8") as h: json.dump(d, h, indent=1, ensure_ascii=False, default=float)
    os.replace(f + ".tmp", f)

def make_tagger(d):
    import torch; from transformers import AutoFeatureExtractor, ASTForAudioClassification
    fe, net = AutoFeatureExtractor.from_pretrained(d), ASTForAudioClassification.from_pretrained(d).eval(); L = net.config.id2label
    G = dict(voice=("Singing", "Speech", "Vocal music", "Choir", "Female singing", "Male singing", "Humming", "Child singing", "A capella"), drums=("Drum", "Drum kit", "Snare drum", "Bass drum", "Percussion", "Hi-hat", "Cymbal", "Drum machine"),
             noise=("Noise", "Hiss", "Static", "Hum", "Distortion"))
    def f(y):
        w = 10 * 16000; b = [y[i:i + w] / (np.abs(y).max() + 1e-6) * .5 for i in range(0, len(y) - w + 1, w)]
        with torch.inference_mode(): p = torch.sigmoid(net(**fe(b, sampling_rate=16000, return_tensors="pt")).logits).numpy()
        r = {k: round(float(max(p[:, i].max() for i in L if L[i] in v)), 3) for k, v in G.items()}
        r["heard"] = ", ".join(f"{L[i]} {p.mean(0)[i]:.2f}" for i in np.argsort(-p.mean(0))[:6]); return r
    return f

def one(f, out, tag):
    """raw take -> mp3 next to its measurements; returns the measurements"""
    k = os.path.basename(f)[:-4]; mp, wav = f"{out}/{k}.mp3", f"{out}/{k}.tmp.wav"
    x, sr = sf.read(f); assert sr == SR; x = x if x.ndim == 2 else x[:, None].repeat(2, 1)
    o, rho, d = loop(x); y = soften(o)
    n = len(y); L = round(n / 1152) * 1152; t = np.linspace(0, n, L, endpoint=False); y = np.vstack([y, y[:1]])   # whole MP3 frames, or the encoder leaves a
    y = np.stack([np.interp(t, np.arange(n + 1), y[:, c]) for c in (0, 1)], 1); sf.write(wav, y, SR, subtype="PCM_24")
    kbps = 128 if len(y) / SR < 98 else 112 if len(y) / SR < 112 else 96
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", f"{kbps}k", "-ar", "48000", "-id3v2_version", "0", "-write_xing", "1", mp], check=True)
    os.remove(wav); gap = sf.info(mp).frames - L                                                                  # millisecond of silence at the wrap
    return dict(measure(mp, tag), gap_samples=gap, loop_match=round(rho, 2), loop_dist=round(d, 4))
