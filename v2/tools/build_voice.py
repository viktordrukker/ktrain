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
    P = L["phrases"]; G = L["game"]; c = {}
    for u in L["units"]:
        name = u["label"] if lang == "en" else u["name"]
        c[f"l_{fid(u['id'])}"] = cap(name) + ("." if lang == "en" else "")
        c[f"lw_{fid(u['id'])}"] = fill(P["letterWord"], L=name, W=u["word"]) if u["word"] else cap(name) + "!"
        c[f"f_{fid(u['id'])}"] = fill(P["find"], L=name)
        if u["word"] and u["word"].upper().startswith(u["label"].upper()): c[f"fl_{fid(u['id'])}"] = fill(G["firstLetter"], W=u["word"])
    for n, w in enumerate(L["numbers"]): c[f"n_{n}"] = cap(w)
    for n, w in enumerate(L["tens"]): c[f"n_{30 + n * 10}"] = cap(w)
    for w in L["read"]:
        c[f"rw_{fid(w['w'])}"] = cap(w["w"].lower()) + "."
        if len(w["syl"]) > 1:
            for x in w["syl"]: c[f"sl_{fid(x)}"] = cap(x.lower()) + "."
    if lang != "en":  # open syllables for the first steps in reading; must match read.ts
        cons, vows = L["cons"], L["vows"]
        for a in cons:
            for b in vows: c[f"sl_{fid(a + b)}"] = cap((a + b).lower()) + "."
        for b in vows:
            for a in cons[:6]: c[f"sl_{fid(b + a)}"] = cap((b + a).lower()) + "."
    for g, group in enumerate(L["sentences"]):
        for i, t in enumerate(group): c[f"st_{g}_{i}"] = t + "."
    for i, t in enumerate(L["typePhrases"]): c[f"tp_{i}"] = cap(t) + "."
    for i, t in enumerate(content["stories"]): c[f"sm_{i}"] = t[lang]
    for t, T in L["topics"].items():
        for k, p in T["parts"].items():
            c[f"ca_{t}_{k}"] = f"{p['name']}. {p['does']}"
            c[f"cq_{t}_{k}"] = p["ask"]
        for i, x in enumerate(T["chains"]):  # the first one keeps its short name
            n = f"{t}_{i}" if i else t
            c[f"cc_{n}"] = x["ask"]; c[f"ce_{n}"] = x["end"]
        for i, x in enumerate(T["why"]):
            c[f"wq_{t}_{i}"] = x["q"]; c[f"wh_{t}_{i}"] = x["hint"]; c[f"wb_{t}_{i}"] = x["because"]
            for k in "abc": c[f"w{k}o_{t}_{i}"] = x[k] + "."
        for k, x in T["early"].items(): c[f"cn_{t}_{k}"] = x
        for i, f in enumerate(T["fix"]): c[f"cd_{t}_{i}"] = f
    for i, x in enumerate(L["clock"]["hour"]): c[f"ck_{i + 1}"] = x
    for i, x in enumerate(L["clock"]["half"]): c[f"ch_{i + 1}"] = x
    for i, x in enumerate(L["clock"]["later"]): c[f"cl_{i + 1}"] = x
    for n, C in enumerate(L["comics"]):
        for i, f in enumerate(C["frames"]): c[f"cm_{n}_{i}"] = f
        for i, o in enumerate(C["options"]): c[f"co_{n}_{i}"] = o["do"].rstrip(".!?") + ("?" if o["do"].endswith("?") else "!" if o["do"].endswith("!") else "."); c[f"cr_{n}_{i}"] = o["then"]
    for i, p in enumerate(P["praise"]): c[f"p_{i}"] = p
    for v in content["colors"]: c[f"c_{v['id']}"] = cap(v[lang]) + "."
    for v in content["shapes"]: c[f"s_{v['id']}"] = cap(v[lang]) + "."
    for k, t in G.items():  # plain phrases; templated ones are expanded above
        if "{" not in t: c[f"g_{k}"] = cap(t)
    for k, t in L["titles"].items(): c[f"t_{k}"] = t
    c["hello"] = P["hello"]; c["try"] = P["tryAgain"]
    for i, t in enumerate(L["missions"]): c[f"ms_{i}"] = t
    return c

async def gen(text, voice, rate, path, sem):
    import edge_tts
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch="+4Hz").save(path); return True
            except Exception as e:
                if os.path.exists(path): os.remove(path)
                if attempt == 3: print("FAIL", path, text, type(e).__name__, flush=True)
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
            async def one(name=name, text=text, p=p, key=key):
                if await gen(text, L["voice"], L.get("rate", "+0%"), p, sem):
                    old[name] = key
                    json.dump(old, open(idx_path, "w"), ensure_ascii=False, indent=0)
            old.pop(name, None); jobs.append(one())
        print(lang, len(want), "clips,", len(jobs), "to generate", flush=True)
        await asyncio.gather(*jobs)
        for f in os.listdir(d):  # drop clips no longer used
            if f.endswith(".mp3") and f[:-4] not in want: os.remove(os.path.join(d, f))
        if custom and os.path.isdir(os.path.join(custom, lang)):
            for f in os.listdir(os.path.join(custom, lang)):
                if f.endswith(".mp3") and f[:-4] in want:
                    shutil.copyfile(os.path.join(custom, lang, f), os.path.join(d, f)); old[f[:-4]] = "custom"
                    print("custom:", lang, f)
        json.dump({k: v for k, v in old.items() if k in want and os.path.exists(os.path.join(d, k + ".mp3"))}, open(idx_path, "w"), ensure_ascii=False, indent=0)
if __name__ == "__main__":
    content = json.load(open(sys.argv[1])); out = sys.argv[2]
    custom = sys.argv[3] if len(sys.argv) > 3 else None
    asyncio.run(main())
