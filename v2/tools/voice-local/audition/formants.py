"""First two formants of the vowel at the start of a short clip. Tells Russian Ы from И where a recogniser cannot:
in this voice И has F2 about 2800-3000 Hz, a good Ы stays near 2500 or lower."""
import sys, numpy as np, librosa

def formants(path, lo=0.08, hi=0.45, first_word=False):
    y, sr = librosa.load(path, sr=11025)
    if first_word:  # "Ы! рысь!": judge only the letter before the first pause
        parts = librosa.effects.split(y, top_db=30, frame_length=512, hop_length=128)
        if len(parts): y = y[parts[0][0]:parts[0][1]]
    iv = librosa.effects.split(y, top_db=30, frame_length=512, hop_length=128)
    if not len(iv): return 0.0, 0.0
    a, end = iv[0][0], iv[-1][1]
    v = y[a + int((end - a) * lo): a + int((end - a) * hi)]
    if len(v) < 300: return 0.0, 0.0
    v = np.append(v[0], v[1:] - 0.97 * v[:-1]).astype(np.float64)
    out = []
    for i in range(0, len(v) - 275, 110):
        f = v[i:i + 275] * np.hamming(275)
        if np.abs(f).max() < 1e-4: continue
        roots = [z for z in np.roots(librosa.lpc(f, order=12)) if z.imag > 0]
        found = sorted((np.angle(z) * sr / (2 * np.pi), -np.log(abs(z)) * sr / np.pi) for z in roots)
        c = [freq for freq, width in found if freq > 200 and width < 500]
        if len(c) >= 2: out.append(c[:2])
    return tuple(float(x) for x in np.round(np.median(out, axis=0))) if out else (0.0, 0.0)

if __name__ == "__main__":
    first = "--first-word" in sys.argv
    for p in [a for a in sys.argv[1:] if a != "--first-word"]: print(p, *formants(p, first_word=first))
