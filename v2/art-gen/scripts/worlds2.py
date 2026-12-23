"""What is hidden behind the moving things of the snow and the sound world.   python worlds2.py <raw> <art-gen>  > jobs.json"""
import json, os, sys
from PIL import Image
KEEP = " Everything else stays exactly as it is: same place, same size, same light, same colours, same fine pencil lines and gouache. No people, no animals, no writing."
P = {
 "snow-empty": "Edit this painting: take away both wooden houses, all lanterns and street lamps, and the big dark fir trees in front at the left and right side. Where they stood there are now the same distant snowy mountains, the small far forest in blue mist and smooth snow. The sky with its stars, the mountains and the snow field stay." + KEEP,
 "snow-houses": "Edit this painting: only the wooden houses with snow on their roofs, the glass lanterns, the lamp posts and the big snowy fir trees in front stay, exactly where they are, same size, same shape, same colours and lines, each tree complete down to its trunk. Behind them and under them there is one plain even flat light grey colour: no sky, no stars, no mountains, no far forest, no snow field. No people, no writing.",
 "sound-empty": "Edit this painting: take away every round paper lantern and all the thin wires they hang on. Behind them there is now the plain dark blue evening sky and the same house walls, windows and balconies. The lamps on the walls and the warm windows stay." + KEEP,
 "sound-houses": "Edit this painting: only the houses on the left and right with their balconies, windows, plants and flower pots stay, exactly where they are, same size, same shape, same colours. Take away all paper lanterns and wires. The sky is now one plain even flat light grey colour." + KEEP,
}
raw, art = sys.argv[1:3]; os.makedirs(f"{raw}/ws-in", exist_ok=True); J = []
for k, p in P.items():
    w = k.split("-")[0]
    for s, z in (("land", (1920, 1088)), ("port", (1088, 1920))):
        f = os.path.abspath(f"{raw}/ws-in/{w}-{s}.png"); Image.open(f"{art}/worlds/{w}-{s}.webp").convert("RGB").resize(z, Image.LANCZOS).save(f); J.append(dict(id=f"{k}-{s}", prompt=p, w=z[0], h=z[1], seed=81, ref=[f]))
print(json.dumps(J, indent=1))
