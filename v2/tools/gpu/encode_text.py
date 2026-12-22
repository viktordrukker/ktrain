"""Only when a text in film.py (AI, NEG) was changed: encodes the texts for Wan into ./text. Downloads 11 GB, runs on the processor, needs 14 GB of memory."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def main():
    import torch; from huggingface_hub import snapshot_download; from transformers import AutoTokenizer, UMT5EncoderModel; from film import AI, NEG, WAN
    m = snapshot_download(WAN, local_dir=f"{HERE}/models/wan", allow_patterns=["text_encoder/*", "tokenizer/*"]) if len(sys.argv) < 2 else sys.argv[1]
    tok = AutoTokenizer.from_pretrained(m, subfolder="tokenizer"); net = UMT5EncoderModel.from_pretrained(m, subfolder="text_encoder", torch_dtype=torch.bfloat16).eval(); os.makedirs(f"{HERE}/text", exist_ok=True)
    for k, p in {**AI, "negative": NEG}.items():
        t = tok(p, max_length=512, truncation=True, add_special_tokens=True, return_tensors="pt")
        with torch.inference_mode(): e = net(t.input_ids, t.attention_mask).last_hidden_state[0]
        np.save(f"{HERE}/text/{k.replace('/', '-')}.npy", e.float().numpy().astype("float16")); print(k, tuple(e.shape), float(e.abs().max()), flush=True)
if __name__ == "__main__": main()
