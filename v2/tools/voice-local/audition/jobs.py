"""Clip list for the audition: python3 jobs.py > jobs.json (names and texts come from tools/build_voice.py)."""
import json, sys
from pathlib import Path
V2 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(V2 / "tools"))
import build_voice as bv  # noqa: E402

bv.content = json.load(open(V2 / "src" / "data" / "content.json", encoding="utf-8"))
L = bv.content["languages"]
EMOTION = {"hello": "hello", "g_readPic": "ask", "g_line": "ask", "n_7": "name", "rw": "name", "sl": "name",
           "st_0_0": "story", "sm_1": "story", "ca_car_engine": "story", "cm_3_1": "serious", "cr_2_0": "tender",
           "p_2": "praise", "g_evening": "whisper"}
RU = ["hello", "g_readPic", "g_line", "n_7", "rw_" + bv.fid("МАШИНА"), "sl_" + bv.fid("МА"), "st_0_0", "sm_1",
      "ca_car_engine", "cm_3_1", "cr_2_0", "p_2", "g_evening"]
SHORT = ["hello", "st_0_0", "sm_1", "ca_car_engine", "cr_2_0"]
jobs = []
for lang, names in (("ru", RU), ("en", SHORT), ("uz", SHORT)):
    clips = bv.clips(lang, L[lang])
    for n in names:
        key = n.split("_")[0] if n.startswith(("rw_", "sl_")) else n
        jobs.append({"lang": lang, "name": n, "text": clips[n], "emotion": EMOTION[key]})
json.dump(jobs, sys.stdout, ensure_ascii=False, indent=1)
