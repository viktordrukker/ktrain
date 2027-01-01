"""Which pictures of the wood are painted already -> src/demo/art.json"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); D=f"{H}/../public/assets/forest"
json.dump(sorted(os.path.relpath(os.path.join(r,f),D)[:-5] for r,_,fs in os.walk(D) for f in fs if f.endswith(".webp")),open(f"{H}/../src/demo/art.json","w"))
P={}
for f in ("own","points","things","birds","beasts"):
    if os.path.exists(f"{D}/{f}.json"): 
        for k,v in json.load(open(f"{D}/{f}.json")).items(): P[k]={**P[k],**v} if isinstance(v,dict) and isinstance(P.get(k),dict) else v
json.dump(P,open(f"{H}/../src/demo/points.json","w"),indent=1,ensure_ascii=False)
