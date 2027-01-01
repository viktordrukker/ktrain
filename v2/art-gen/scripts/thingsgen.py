"""gen.py for the things: jobs may be seamless in any direction ("tile": "x", "y" or "xy"), job files are read again after every picture, so work can be added to a running painter; the first file in the alphabet goes first.
Usage: python thingsgen.py <out dir> <folder with job files> ; an empty file `stop` in that folder ends it"""
import gc, glob, json, os, sys, time
import torch
from PIL import Image
from diffusers import Flux2KleinPipeline
from gen import MODEL, REV, emb_path, encode

def drum(w, h, axes):
    """between the steps the unfinished picture is turned like a drum, so no row or column stays an edge"""
    W, H = w // 16, h // 16
    def turn(pipe, i, t, kw):
        x = kw["latents"]; b, n, c = x.shape; kw["latents"] = x.view(b, H, W, c).roll((round(H * .382) if "y" in axes else 0, round(W * .382) if "x" in axes else 0), (1, 2)).reshape(b, n, c); return kw
    return turn
def decode(pipe, x, axes, pad=8):
    if "x" in axes: x = torch.cat([x[..., -pad:], x, x[..., :pad]], -1)
    if "y" in axes: x = torch.cat([x[..., -pad:, :], x, x[..., :pad, :]], -2)
    im = pipe.image_processor.postprocess(pipe.vae.decode(x, return_dict=False)[0])[0]; a, b = pad * 8 * ("x" in axes), pad * 8 * ("y" in axes); return im.crop((a, b, im.width - a, im.height - b))

out, folder = sys.argv[1:3]; os.makedirs(out, exist_ok=True); path = lambda j: os.path.join(out, j["id"] + ".png"); pipe = None
def waiting(): return [j for f in sorted(glob.glob(f"{folder}/*.json")) for j in json.load(open(f)) if not os.path.exists(path(j)) and all(os.path.exists(r) for r in j.get("ref", []))]
while not os.path.exists(f"{folder}/stop"):
    jobs = waiting()
    if not jobs: time.sleep(5); continue
    j = jobs[0]
    if not os.path.exists(emb_path(j["prompt"])): pipe = None; gc.collect(); encode([k["prompt"] for k in jobs])   # the reader and the painter do not fit in together
    if pipe is None: pipe = Flux2KleinPipeline.from_pretrained(MODEL, revision=REV, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); pipe.vae.to(memory_format=torch.channels_last); pipe.set_progress_bar_config(disable=True)
    t = time.time(); ref = [Image.open(r).convert("RGB") for r in j.get("ref", [])] or None; ax = j.get("tile")
    with torch.inference_mode():
        im = pipe(image=ref, prompt_embeds=torch.load(emb_path(j["prompt"])), width=j["w"], height=j["h"], guidance_scale=1.0, num_inference_steps=j.get("steps", 4), generator=torch.Generator("cpu").manual_seed(j["seed"]),
                  **(dict(callback_on_step_end=drum(j["w"], j["h"], ax), output_type="latent") if ax else {})).images
        im = decode(pipe, im, ax) if ax else im[0]
    im.save(path(j)); print(f"{j['id']} {time.time()-t:.0f}s", flush=True)
