"""Pictures for the film boards: FLUX.2 [klein] 4B (Apache 2.0), the same model that painted the heroes.
usage: film_paint.py MODEL OUT film[:shot,shot] [seed ...]
Text is encoded first and the encoder is dropped, so 12 GB of memory are enough. "from" is an earlier shot to repaint, "aya" adds our heroine.
"""
import sys, os, gc, hashlib, time, torch
from PIL import Image
from diffusers import Flux2KleinPipeline
HERO = os.path.join(os.path.dirname(__file__), "../../public/assets/heroes/")
STYLE = (" Hand-drawn anime film still, fine dark ink outlines, soft watercolour shading, muted natural colours, warm gentle light, calm composition, "
         "clean uncluttered background. No text, no letters, no logos.")
SHEET = " Hand-drawn anime illustration, fine dark ink outlines, soft watercolour shading, muted natural colours. No text, no letters, no logos."
AYA = ("the girl from the reference picture, about ten years old, black bob haircut with straight bangs and a small brass hair clip, "
       "thick rust-red knitted scarf, mustard yellow jacket, dark green trousers, brown lace-up boots; no bag, no paper boat")
PLACE = "a wide green mountain meadow, low blue mountains far away, pale sky with a few clouds"
S = {
 "house": {
  "tilt": dict(aya=1, p=f"In {PLACE}, {AYA}, kneels on the grass on the left and looks puzzled at a small toy house made of wooden blocks with a red roof. The toy house has sunk into soft wet mud on one side and leans strongly to the right. Her hands rest on her knees."),
  "plate": dict(p="A flat side view like a cutaway page in a picture book. Upper two thirds: " + PLACE + ", completely empty. Lower third: the ground is cut straight across, one perfectly horizontal straight grass edge runs over the whole width, under it even horizontal layers of brown soil with a few small stones. Nothing is built, no pit, no people, no objects."),
  "front": dict(sheet=1, p="Exact flat front elevation of one small one-storey house, no perspective, no side walls visible: a wide rectangular red-brick wall with a green wooden door in the middle and one square white wooden window with glass on each side of the door, and a wide sloped red clay tile roof with straight eaves on top. The whole house is centred on a plain pure white background, no ground, no grass, no shadow, no chimney."),
  "digger": dict(sheet=1, p="One small yellow excavator seen exactly from the side, facing right, its arm bent and its bucket low in front on the right. Plain pure white background, no ground, no shadow, no driver."),
  "aya": dict(aya=1, sheet=1, p="Full figure of " + AYA + ". She stands turned to the right, seen from the side, looks up to the right and smiles gently, both arms relaxed at her sides, empty hands. Plain pure white background, no shadow, the whole figure from hair to boots is visible."),
 },
 "daynight": {
  "lamp": dict(aya=1, p=f"A cosy wooden room at night with shelves of books, dark blue window. {AYA}, sits at a table on the right and holds a plain light blue ball the size of a melon with both hands. On the left side of the table stands a small round lamp with a bare glowing warm bulb. The lamp lights her face and the left side of the ball."),
  "room": dict(p="A dark cosy wooden room at night, softly out of focus, bookshelves in shadow, empty table top along the bottom edge. On the far left of the table stands a small round table lamp with a bare glowing warm bulb, light falls to the right. The middle and the right side of the picture are empty and dark. No people."),
  "space": dict(p="Deep dark blue space painted in watercolour, small scattered soft stars. On the far left edge a big warm glowing golden sun, only its right half is visible, soft halo. The middle and the right side are empty. No planets, no people."),
  "day": {"from": "../house/front", "p": f"Bright sunny day in {PLACE}. The house from the reference picture stands in the middle distance on the grass, sun high in the sky, short shadows. No people."},
  "night": {"from": "day", "p": "Keep the same house, camera, meadow and mountains. It is now a deep calm night: dark blue sky with stars, no sun, no moon, the meadow is dark blue-green, warm yellow light in both windows."},
  "morning": {"from": "day", "aya": 1, "p": "Keep the same house, camera and meadow. It is early morning: the sun rises over the mountains on the horizon, pink and golden sky, long soft shadows. On the grass on the left stands " + AYA + ", seen from behind and slightly from the side, looking at the rising sun, arms relaxed."},
 }}

def main():
    model, out, what, *seeds = sys.argv[1:]; seeds = [int(s) for s in seeds] or [1]
    film, _, only = what.partition(":"); shots = {k: v for k, v in S[film].items() if not only or k in only.split(",")}
    os.makedirs(f"{out}/emb", exist_ok=True); out = f"{out}/{film}"; os.makedirs(out, exist_ok=True); emb = {}
    FULL = lambda v: v["p"] + (SHEET if v.get("sheet") else STYLE)
    ef = lambda p: f"{out}/../emb/{hashlib.md5(p.encode()).hexdigest()}.pt"
    miss = [FULL(v) for v in shots.values() if not os.path.exists(ef(FULL(v)))]
    if miss:
        te = Flux2KleinPipeline.from_pretrained(model, transformer=None, vae=None, torch_dtype=torch.bfloat16)
        with torch.inference_mode():
            for p in miss: torch.save(te.encode_prompt(prompt=p, device="cpu")[0].clone(), ef(p))
        del te; gc.collect(); print("texts encoded", flush=True)
    pipe = Flux2KleinPipeline.from_pretrained(model, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); pipe.set_progress_bar_config(disable=True)
    if torch.cuda.is_available(): pipe.enable_model_cpu_offload()
    for k, v in shots.items():
        for s in seeds:
            t = time.time(); ref = []
            if "from" in v: ref.append(Image.open(f"{out}/{v['from']}.png").convert("RGB"))   # the take that was chosen
            if v.get("aya"):
                h = Image.open(HERO + "sky-calm.webp").convert("RGBA"); b = Image.new("RGB", h.size, "#fff"); b.paste(h, (0, 0), h); ref.append(b.resize((432, 896)))
            with torch.inference_mode():
                im = pipe(image=ref or None, prompt_embeds=torch.load(ef(FULL(v))), width=1280, height=720, num_inference_steps=4, guidance_scale=1.0,
                          generator=torch.Generator("cpu").manual_seed(s)).images[0]
            im.save(f"{out}/{k}-{s}.png")
            if not os.path.exists(f"{out}/{k}.png") or len(seeds) == 1: im.save(f"{out}/{k}.png")
            print(f"done {k}-{s} {time.time()-t:.0f}s", flush=True)
if __name__ == "__main__": main()
