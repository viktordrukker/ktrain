"""Which pictures of the wood are painted already -> src/demo/art.json"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); D=f"{H}/../public/assets/forest"
json.dump(sorted(f[:-5] for f in os.listdir(D) if f.endswith(".webp")),open(f"{H}/../src/demo/art.json","w"))
