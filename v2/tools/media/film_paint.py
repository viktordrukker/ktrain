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
AYA = ("the girl from the reference picture, about ten years old, black bob haircut with straight bangs and a small brass hair clip, "
       "thick rust-red knitted scarf, mustard yellow jacket, dark green trousers, brown lace-up boots; no bag, no paper boat")
PLACE = "a wide green mountain meadow, low blue mountains far away, pale sky with a few clouds"
KEEP = "Keep the same camera, the same meadow, the same mountains and the same light. "
CUT = "Seen straight from the side like a picture-book cutaway: the ground is sliced open at the bottom so the brown soil layers can be seen. "
S = {
 "house": {
  "tilt": dict(aya=1, p=f"In {PLACE}, {AYA}, kneels on the grass on the left and looks puzzled at a small toy house made of wooden blocks with a red roof. The toy house has sunk into soft wet mud on one side and leans strongly to the right. Her hands rest on her knees."),
  "pit": dict(p=f"Building site in {PLACE}. {CUT}In the middle a wide rectangular pit with straight walls and a flat bottom has been dug into the ground, completely empty. A small yellow excavator stands on the grass at the left edge, a heap of brown soil at the far left. No house, no people."),
  "base": {"from": "pit", "p": KEEP + "Remove the excavator. The pit is now filled with a solid light grey concrete foundation, a thick flat block that fits the pit exactly and rises slightly above the grass. Nothing stands on the foundation yet."},
  "walls": {"from": "base", "p": KEEP + "On top of the grey concrete foundation stand new red-brick walls of a one-storey house, seen from the front, with one empty door opening in the middle and two empty square window openings. No roof: the walls are open at the top, sky visible above them. The foundation under the walls stays visible."},
  "slab": {"from": "walls", "p": KEEP + "Add a tall yellow tower crane behind on the right. One wide flat grey concrete slab, as wide as the house, lies on top of the brick walls and covers them. No roof."},
  "roof": {"from": "slab", "p": KEEP + "Remove the crane. The house now has a finished sloped red tile roof sitting on the grey slab. The window openings are still empty and dark, without glass. Grey clouds and a light soft rain, the inside is dry."},
  "windows": {"from": "roof", "p": KEEP + "The rain has stopped, the sky is clear. White wooden windows with glass panes are now fitted in both openings and a green wooden door in the doorway."},
  "done": {"from": "windows", "aya": 1, "p": "Keep the same house, camera and meadow. It is a golden evening, warm yellow light shines from both windows. On the grass on the left of the house stands " + AYA + ". She stands seen from the side, looks at the house and smiles, arms relaxed at her sides."},
 },
 "daynight": {
  "lamp": dict(aya=1, p=f"A cosy wooden room at night with shelves of books, dark blue window. {AYA}, sits at a table on the right and holds a plain light blue ball the size of a melon with both hands. On the left side of the table stands a small round lamp with a bare glowing warm bulb. The lamp lights her face and the left side of the ball."),
  "room": dict(p="A dark cosy wooden room at night, softly out of focus, bookshelves in shadow, empty table top along the bottom edge. On the far left of the table stands a small round table lamp with a bare glowing warm bulb, light falls to the right. The middle and the right side of the picture are empty and dark. No people."),
  "space": dict(p="Deep dark blue space painted in watercolour, small scattered soft stars. On the far left edge a big warm glowing golden sun, only its right half is visible, soft halo. The middle and the right side are empty. No planets, no people."),
  "day": dict(p=f"Bright sunny day in {PLACE}. A small red-brick house with a sloped red tile roof, two white windows and a green door stands in the middle, sun high in the sky, short shadows. No people."),
  "night": {"from": "day", "p": "Keep the same house, camera, meadow and mountains. It is now a deep calm night: dark blue sky with stars, no sun, no moon, the meadow is dark blue-green, warm yellow light in both windows."},
  "morning": {"from": "day", "aya": 1, "p": "Keep the same house, camera and meadow. It is early morning: the sun rises over the mountains on the horizon, pink and golden sky, long soft shadows. On the grass on the left stands " + AYA + ", seen from behind and slightly from the side, looking at the rising sun, arms relaxed."},
 }}

def main():
    model, out, what, *seeds = sys.argv[1:]; seeds = [int(s) for s in seeds] or [1]
    film, _, only = what.partition(":"); shots = {k: v for k, v in S[film].items() if not only or k in only.split(",")}
    os.makedirs(f"{out}/emb", exist_ok=True); out = f"{out}/{film}"; os.makedirs(out, exist_ok=True); emb = {}
    ef = lambda p: f"{out}/../emb/{hashlib.md5(p.encode()).hexdigest()}.pt"
    miss = [v["p"] + STYLE for v in shots.values() if not os.path.exists(ef(v["p"] + STYLE))]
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
                im = pipe(image=ref or None, prompt_embeds=torch.load(ef(v["p"] + STYLE)), width=1280, height=720, num_inference_steps=4, guidance_scale=1.0,
                          generator=torch.Generator("cpu").manual_seed(s)).images[0]
            im.save(f"{out}/{k}-{s}.png")
            if not os.path.exists(f"{out}/{k}.png") or len(seeds) == 1: im.save(f"{out}/{k}.png")
            print(f"done {k}-{s} {time.time()-t:.0f}s", flush=True)
if __name__ == "__main__": main()
