"""Generate all voice clips with Edge neural TTS.  Usage: python build_voice.py <content.json> <outdir> [customdir]
Clip names must match src/content.ts (voice.*). Clips are cached: a clip is regenerated only if its text changed.
Files in <customdir>/<lang>/<name>.mp3 (your own recordings) replace generated ones.
Clips made on a laptop by tools/voice-local (index value "local:...|<text>") are kept while their text is unchanged.
Importable: tools/voice-local uses clips() to get the same names and texts."""
import asyncio, json, os, shutil, sys

def fid(s): return "-".join(format(ord(c), "x") for c in s)
def cap(s): return s[:1].upper() + s[1:]
def fill(t, **kw):
    for k, v in kw.items(): t = t.replace("{" + k + "}", v)
    return cap(t)

def clips(lang, L):
    P = L["phrases"]; c = {}
    for u in L["units"]:
        name = u["label"] if lang == "en" else u["name"]
        c[f"l_{fid(u['id'])}"] = cap(name) + ("." if lang == "en" else "")
        c[f"lw_{fid(u['id'])}"] = fill(P["letterWord"], L=name, W=u["word"]) if u["word"] else cap(name) + "!"
        c[f"f_{fid(u['id'])}"] = fill(P["find"], L=name)
    for n, w in enumerate(L["digits"]):
        c[f"d_{n}"] = cap(w) + "!"
        c[f"fd_{n}"] = fill(P["findDigit"], N=w)
    for w in L["words"]:
        t = w["text"].lower()
        c[f"bw_{fid(w['id'])}"] = fill(P["buildWord"], W=t)
        c[f"wd_{fid(w['id'])}"] = fill(P["wordDone"], W=t)
    for i, p in enumerate(P["praise"]): c[f"p_{i}"] = p
    G = L["game"]
    for v in content["vocab"]:
        c[f"v_{v['emoji']}"] = fill(G["this"], X=v[lang]); c[f"vw_{v['emoji']}"] = fill(G["where"], X=v[lang])
    for v in content["colors"]:
        c[f"c_{v['id']}"] = fill(G["this"], X=v[lang]); c[f"cw_{v['id']}"] = fill(G["whereColor"], X=v[lang])
    for v in content["shapes"]:
        c[f"s_{v['id']}"] = fill(G["this"], X=v[lang]); c[f"sw_{v['id']}"] = fill(G["whereShape"], X=v[lang])
    for k, t in G.items():  # plain phrases; templated ones are expanded above/below
        if "{" not in t: c[f"g_{k}"] = t
    for k, t in L["titles"].items(): c[f"t_{k}"] = t
    for u in L["units"]:  # "Арбуз! С какой буквы начинается?" — only words that really start with the letter
        if u["word"] and u["word"].upper().startswith(u["label"].upper()):
            c[f"fl_{fid(u['id'])}"] = fill(G["firstLetter"], W=u["word"])
    c["hello"] = P["hello"]; c["try"] = P["tryAgain"]
    word = {v["emoji"]: v[lang] for v in content["vocab"]}; S = L["soundPhrases"]
    for e, syl in L["syllables"].items():
        parts = " ".join(cap(x) + "." for x in syl)
        c[f"sy_{e}"] = fill(S["blend"], S=parts); c[f"sx_{e}"] = parts; c[f"sc_{e}"] = fill(S["clap"], W=word[e])
    for group in L["firstSound"]:
        for e in group: c[f"fs_{e}"] = fill(S["first"], W=word[e])
    for o in content["order"]: c[f"or_{o['id']}"] = o[lang]
    for i, f in enumerate(content["feelings"]): c[f"fe_{i}"] = f[lang] + " " + G["feel"]
    for k, t in L["feelHelp"].items(): c[f"fh_{k}"] = t
    for i, t in enumerate(L["missions"]): c[f"ms_{i}"] = t
    return c

async def gen(text, voice, rate, path, sem):
    import edge_tts
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch="+4Hz").save(path); return
            except Exception as e:
                if attempt == 3: print("FAIL", path, text, e)
                await asyncio.sleep(1 + attempt * 2)

async def main():
    sem = asyncio.Semaphore(4)
    for lang, L in content["languages"].items():
        d = os.path.join(out, lang); os.makedirs(d, exist_ok=True)
        idx_path = os.path.join(d, "index.json")
        old = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
        want = clips(lang, L)
        jobs = []
        for name, text in want.items():
            p = os.path.join(d, name + ".mp3")
            key = f"{L['voice']}|{L.get('rate','')}|{text}"
            have = os.path.exists(p) and os.path.getsize(p) > 0
            if have and (old.get(name) == key or (old.get(name, "").startswith("local:") and old[name].endswith("|" + text))): continue
            jobs.append(gen(text, L["voice"], L.get("rate", "+0%"), p, sem)); old[name] = key
        print(lang, len(want), "clips,", len(jobs), "to generate", flush=True)
        await asyncio.gather(*jobs)
        for f in os.listdir(d):  # drop clips no longer used
            if f.endswith(".mp3") and f[:-4] not in want: os.remove(os.path.join(d, f))
        if custom and os.path.isdir(os.path.join(custom, lang)):
            for f in os.listdir(os.path.join(custom, lang)):
                if f.endswith(".mp3") and f[:-4] in want:
                    shutil.copyfile(os.path.join(custom, lang, f), os.path.join(d, f)); old[f[:-4]] = "custom"
                    print("custom:", lang, f)
        json.dump({k: v for k, v in old.items() if k in want}, open(idx_path, "w"), ensure_ascii=False, indent=0)
if __name__ == "__main__":
    content = json.load(open(sys.argv[1])); out = sys.argv[2]
    custom = sys.argv[3] if len(sys.argv) > 3 else None
    asyncio.run(main())
