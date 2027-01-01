"""Which pictures of the wood are painted already -> src/demo/art.json"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); D=f"{H}/../public/assets/forest"
json.dump(sorted(os.path.relpath(os.path.join(r,f),D)[:-5] for r,_,fs in os.walk(D) for f in fs if f.endswith(".webp")),open(f"{H}/../src/demo/art.json","w"))
import shutil; shutil.copy(f"{D}/points.json", f"{H}/../src/demo/points.json")
