"""Original cartoon characters and world backgrounds for ktrain v2, generated locally (NVIDIA GPU, 8 GB is enough).

Model: Stable Diffusion XL (stabilityai/stable-diffusion-xl-base-1.0, CreativeML OpenRAIL++-M) + fp16 VAE fix.
Poses keep the character's look with IP-Adapter (h94/IP-Adapter, Apache-2.0) fed with the chosen main picture.
Background removal for characters: rembg (isnet-general-use).

Steps (run from the v2/ folder):
  python tools/art-local/make_art.py heroes            # 6 candidates of each character -> art-local-out/index.html
  python tools/art-local/make_art.py pick mira 3        # choose the main look (same for bip, murka)
  python tools/art-local/make_art.py poses             # every pose, 3 candidates each, in the chosen look
  python tools/art-local/make_art.py backgrounds       # 4 candidates of every world, landscape + portrait
  python tools/art-local/make_art.py choose            # write your choices into art-local-out/choices.json (see README)
  python tools/art-local/make_art.py export            # cut out characters, size, save to public/assets/art/

The characters are our own (no characters from existing cartoons): Mira, a little superhero girl; Bip, a small
inventor robot; Murka, a playful kitten. They host the games and react to the child."""
import argparse, html, json, sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
OUT = V2 / "art-local-out"
ART = V2 / "public" / "assets" / "art"

STYLE = ("3d animated cartoon, cute and friendly, big expressive eyes, rounded shapes, soft studio lighting, "
         "vibrant saturated colors, high quality children's animated series render")
CHAR_TAIL = "full body, centered, standing, plain pure white background, no shadow on background"
NEG = ("scary, creepy, horror, realistic photo, uncanny, text, letters, watermark, logo, signature, extra limbs, "
       "extra fingers, deformed, blurry, lowres, dark, gloomy, weapon, nsfw")

HEROES = {
    "mira": "a cheerful 6-year-old girl superhero, dark hair in two space buns, purple suit with a golden star emblem, "
            "short teal cape, small golden boots, kind smile",
    "bip": "a small round friendly robot inventor, glossy sky-blue round body, orange glowing antenna ball, "
           "screen face with big happy cartoon eyes, short arms holding a tiny wrench, little wheels",
    "murka": "a fluffy ginger kitten standing upright on two legs, big green eyes, pink bow on one ear, white paws, "
             "playful and curious",
}
POSES = {
    "wave": "waving hello with one hand, smiling",
    "happy": "jumping with joy, big open smile",
    "think": "thinking, one finger on the chin, looking up curiously",
    "wow": "surprised and delighted, mouth open in amazement, hands on cheeks",
    "cheer": "cheering with both arms raised high, celebrating",
    "point": "pointing to the right side with one hand, encouraging",
    "oops": "slightly embarrassed, shrugging with a small sheepish smile",
}
WORLDS = {
    "meadow": "a sunny magical meadow with a rainbow, colorful flowers, soft rolling green hills, fluffy clouds, butterflies",
    "ice": "a sparkling ice kingdom, an ice castle with crystal towers on a hill, snowy mountains, gentle aurora in a pale sky",
    "stage": "a bright pop concert stage with colorful spotlights, purple and pink lights, stars, sparkles, empty stage",
    "heroes": "a fairy-tale wooden fortress with carved towers on green hills, birch trees, a winding road, warm sunny day",
    "map": "a fairy-tale world map seen from above, a winding road through meadows, a forest, a snowy mountain, a castle and a sea",
    "workshop": "a cozy inventor's workshop with shelves of colorful gears, toy parts, building blocks and tools, warm light",
}
BG_STYLE = "children's animated movie background painting, wide establishing shot, no people, no characters, no text"
SIZES = {"land": (1344, 768), "port": (768, 1344)}

_pipe = None
def pipe(ip_adapter=False):
    global _pipe
    import torch
    from diffusers import StableDiffusionXLPipeline, AutoencoderKL
    if _pipe is None:
        vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
        _pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", vae=vae,
                                                          torch_dtype=torch.float16, variant="fp16", use_safetensors=True)
        _pipe.enable_model_cpu_offload()  # fits an 8 GB laptop GPU
        _pipe.enable_vae_tiling()
    if ip_adapter and not getattr(_pipe, "_kt_ip", False):
        _pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter_sdxl.bin")
        _pipe._kt_ip = True
    return _pipe

def gen(prompt, path: Path, seed: int, size=(1024, 1024), ref=None, ref_scale=0.6, steps=30):
    import torch
    if path.exists(): return
    p = pipe(ip_adapter=ref is not None)
    kw = {}
    if ref is not None:
        from PIL import Image
        p.set_ip_adapter_scale(ref_scale)
        kw["ip_adapter_image"] = Image.open(ref).convert("RGB")
    img = p(prompt=prompt, negative_prompt=NEG, width=size[0], height=size[1], num_inference_steps=steps,
            guidance_scale=6.0, generator=torch.Generator("cpu").manual_seed(seed), **kw).images[0]
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print("  ", path.relative_to(OUT), flush=True)

def sheet():
    """One page with every generated picture, grouped by folder, with its file name to choose by."""
    groups = {}
    for f in sorted(OUT.rglob("*.png")):
        groups.setdefault(str(f.parent.relative_to(OUT)), []).append(f)
    body = ""
    for g, files in groups.items():
        body += f"<h2>{html.escape(g)}</h2><div class=row>" + "".join(
            f"<figure><img src='{html.escape(str(f.relative_to(OUT)).replace(chr(92), '/'))}'><figcaption>{f.stem}</figcaption></figure>"
            for f in files) + "</div>"
    (OUT / "index.html").write_text("<!doctype html><meta charset=utf-8><style>body{font:15px system-ui;margin:20px;background:#eef}"
        ".row{display:flex;flex-wrap:wrap;gap:10px}figure{margin:0;background:#fff;padding:6px;border-radius:8px}"
        "img{height:220px;display:block}</style>" + body, encoding="utf-8")
    print("look:", OUT / "index.html")

def chosen() -> dict:
    p = OUT / "choices.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

# ---------------------------------------------------------------- commands
def cmd_heroes(a):
    for name, desc in HEROES.items():
        for i in range(a.n):
            gen(f"{desc}, {POSES['wave']}, {CHAR_TAIL}, {STYLE}", OUT / "heroes" / name / f"{i + 1}.png", 1000 + i)
    sheet()

def cmd_pick(a):
    src = OUT / "heroes" / a.name / f"{a.n}.png"
    if not src.exists(): sys.exit(f"not found: {src}")
    c = chosen(); c.setdefault("heroes", {})[a.name] = str(src.relative_to(OUT)).replace("\\", "/")
    (OUT / "choices.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    print("main look of", a.name, "=", src.name)

def cmd_poses(a):
    c = chosen().get("heroes", {})
    for name, desc in HEROES.items():
        if name not in c: print(f"skip {name}: run 'pick {name} <n>' first"); continue
        ref = OUT / c[name]
        for pose, pdesc in POSES.items():
            for i in range(a.n):
                gen(f"{desc}, {pdesc}, {CHAR_TAIL}, {STYLE}", OUT / "poses" / name / f"{pose}-{i + 1}.png", 2000 + i,
                    ref=ref, ref_scale=a.ref)
    sheet()

def cmd_backgrounds(a):
    for world, desc in WORLDS.items():
        for orient, size in SIZES.items():
            for i in range(a.n):
                gen(f"{desc}, {BG_STYLE}, {STYLE}", OUT / "bg" / world / f"{orient}-{i + 1}.png", 3000 + i, size=size)
    sheet()

def cmd_choose(a):
    """Write a choices.json template: the first candidate everywhere. Edit the numbers, then run export."""
    c = chosen()
    c.setdefault("poses", {})
    for name in HEROES:
        for pose in POSES:
            c["poses"].setdefault(f"{name}-{pose}", 1)
    c.setdefault("bg", {})
    for world in WORLDS:
        for orient in SIZES:
            c["bg"].setdefault(f"{world}-{orient}", 1)
    (OUT / "choices.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    print("edit", OUT / "choices.json", "(candidate numbers from index.html), then run: export")

def cmd_export(a):
    from PIL import Image
    from rembg import remove, new_session
    c = chosen()
    sess = new_session("isnet-general-use")
    (ART / "char").mkdir(parents=True, exist_ok=True); (ART / "bg").mkdir(parents=True, exist_ok=True)
    for key, n in c.get("poses", {}).items():
        name, pose = key.split("-", 1)
        src = OUT / "poses" / name / f"{pose}-{n}.png"
        if not src.exists(): print("missing", src); continue
        im = remove(Image.open(src).convert("RGB"), session=sess)  # RGBA, transparent background
        im = im.crop(im.getbbox())
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(ART / "char" / f"{key}.webp", "WEBP", quality=86, method=6)
        print("char", key)
    for key, n in c.get("bg", {}).items():
        world, orient = key.rsplit("-", 1)
        src = OUT / "bg" / world / f"{orient}-{n}.png"
        if not src.exists(): print("missing", src); continue
        im = Image.open(src).convert("RGB")
        im.thumbnail((1600, 1600), Image.LANCZOS)
        im.save(ART / "bg" / f"{key}.webp", "WEBP", quality=80, method=6)
        print("bg", key)
    (ART / "manifest.json").write_text(json.dumps({
        "chars": sorted(p.stem for p in (ART / "char").glob("*.webp")),
        "bg": sorted(p.stem for p in (ART / "bg").glob("*.webp"))}, indent=1), encoding="utf-8")
    print("Done. Commit public/assets/art and push the v2 branch.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("heroes"); s.add_argument("-n", type=int, default=6)
    s = sub.add_parser("pick"); s.add_argument("name", choices=list(HEROES)); s.add_argument("n", type=int)
    s = sub.add_parser("poses"); s.add_argument("-n", type=int, default=3); s.add_argument("--ref", type=float, default=0.6, help="how strongly poses follow the main look")
    s = sub.add_parser("backgrounds"); s.add_argument("-n", type=int, default=4)
    sub.add_parser("choose"); sub.add_parser("export"); sub.add_parser("sheet")
    a = ap.parse_args()
    {"heroes": cmd_heroes, "pick": cmd_pick, "poses": cmd_poses, "backgrounds": cmd_backgrounds,
     "choose": cmd_choose, "export": cmd_export, "sheet": lambda a: sheet()}[a.cmd](a)

if __name__ == "__main__":
    main()
