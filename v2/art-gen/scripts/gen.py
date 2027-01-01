"""Paints the pictures described in a job file with FLUX.2 [klein] 4B on a plain CPU.
Usage: python gen.py <jobs.json> <out dir> [--only id,id]
A job: {"id","prompt","w","h","seed", "ref": [pictures to edit], "steps": 4, "tile": true = seamless left to right, "y" = seamless up and down}. A picture in "ref" is looked for here, next to the job file, or ("out:<id>") among the
results, so a second state can be painted from a first one of the same run. Pictures that exist are skipped, so a
stopped run simply continues (`touch yield` in the working folder stops it politely). The text encoder and the painter never sit in memory together (15 GB is enough)."""
import argparse, gc, hashlib, json, os, time
import torch
from PIL import Image
from diffusers import Flux2KleinPipeline

MODEL, REV = "black-forest-labs/FLUX.2-klein-4B", "e7b7dc27f91deacad38e78976d1f2b499d76a294"
CACHE = os.environ.get("ART_CACHE", os.path.expanduser("~/art/embeds"))

def emb_path(prompt): return os.path.join(CACHE, hashlib.sha1(prompt.encode()).hexdigest() + ".pt")

def encode(prompts):
    todo = [p for p in dict.fromkeys(prompts) if not os.path.exists(emb_path(p))]
    if not todo: return
    os.makedirs(CACHE, exist_ok=True); t = time.time()
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, revision=REV, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.inference_mode():
        for p in todo:
            e, _ = pipe.encode_prompt(prompt=p, device="cpu", max_sequence_length=512)
            torch.save(e.clone(), emb_path(p) + ".tmp"); os.replace(emb_path(p) + ".tmp", emb_path(p))
    del pipe; gc.collect(); print(f"read {len(todo)} prompts in {time.time()-t:.0f}s", flush=True)

def ring(w, h, down=False):
    """a picture whose right edge continues its left edge: between the steps the unfinished picture is turned like a drum, so no column stays an edge"""
    W, H = w // 16, h // 16
    def turn(pipe, i, t, kw):
        x = kw["latents"]; b, n, c = x.shape; kw["latents"] = x.view(b, H, W, c).roll(round((H if down else W) * .382), 1 if down else 2).reshape(b, n, c); return kw
    return turn

def unring(pipe, x, pad=8, down=False):
    """decodes with a piece of the other edge on both sides"""
    if down: x = x.transpose(-1, -2)   # the two edges are glued along the last axis, whichever way the picture repeats
    x = torch.cat([x[..., -pad:], x, x[..., :pad]], -1); x = x.transpose(-1, -2) if down else x; im = pipe.image_processor.postprocess(pipe.vae.decode(x, return_dict=False)[0])[0]
    return im.crop((0, pad * 8, im.width, im.height - pad * 8) if down else (pad * 8, 0, im.width - pad * 8, im.height))

def main():
    a = argparse.ArgumentParser(); a.add_argument("jobs"); a.add_argument("out"); a.add_argument("--only"); a = a.parse_args()
    jobs = json.load(open(a.jobs)); only = set(a.only.split(",")) if a.only else None
    os.makedirs(a.out, exist_ok=True); path = lambda j: os.path.join(a.out, j["id"] + ".png")
    here = os.path.dirname(os.path.abspath(a.jobs)); find = lambda r: os.path.join(a.out, r[4:] + ".png") if r.startswith("out:") else r if os.path.exists(r) else os.path.join(here, r)
    lost = {r for j in jobs for r in j.get("ref", []) if not r.startswith("out:") and not os.path.exists(find(r))}
    if lost: raise SystemExit(f"missing pictures: {sorted(lost)}")
    jobs = [j for j in jobs if not os.path.exists(path(j)) and (not only or j["id"] in only)]
    if not jobs: return print("nothing to paint")
    encode([j["prompt"] for j in jobs])
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, revision=REV, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    gpu = torch.cuda.is_available()
    if gpu:   # 8 GB of video memory: the painter stays in ordinary memory and its blocks visit the card in turn
        pipe.transformer.enable_group_offload(onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=2, use_stream=True); pipe.vae.to("cuda")
    else: pipe.vae.to(memory_format=torch.channels_last)  # three times faster decoding on this processor
    pipe.set_progress_bar_config(disable=True); pipe.vae.enable_tiling() if max(j["w"] * j["h"] for j in jobs) > 1.3e6 else None
    for j in jobs:
        if os.path.exists("yield"): print("stopped between pictures", flush=True); break  # `touch yield` lets other work in
        t = time.time(); ref = [Image.open(find(r)).convert("RGB") for r in j.get("ref", [])] or None
        with torch.inference_mode():
            tile = dict(callback_on_step_end=ring(j["w"], j["h"], j.get("tile") == "y"), output_type="latent") if j.get("tile") else {}
            im = pipe(image=ref, prompt_embeds=torch.load(emb_path(j["prompt"])).to("cuda" if gpu else "cpu"), width=j["w"], height=j["h"], guidance_scale=1.0,
                      num_inference_steps=j.get("steps", 4), generator=torch.Generator("cpu").manual_seed(j["seed"]), **tile).images
            im = unring(pipe, im, down=j.get("tile") == "y") if tile else im[0]
        im.save(path(j)); print(f"{j['id']} {time.time()-t:.0f}s", flush=True)

if __name__ == "__main__": main()
