"""Second states of finished forest paintings: the same thing lit, awake, closed... python forestedit.py <work dir>"""
import json, os, sys
W = sys.argv[1]; R = os.path.abspath(os.path.join(W, "forest-raw"))
SAME = " Everything else stays exactly as it is: the same place, size, outline, details and pencil lines, and the flat plain lilac background, without any glow on the background."
def ed(id, src, text, w, h, seeds=(1,)): return [dict(id=f"{id}-{s}", prompt="Edit this painting. " + text + SAME, w=w, h=h, seed=s, ref=[f"{R}/{src}.png"]) for s in seeds]
LIT = "The mushroom now glows from inside like a paper lantern: the cap shines in soft warm golden light, brightest in its large smooth middle, which stays clean and empty; the gills under the cap glow amber, and a little golden light falls on the stem, the moss and the leaves. Still watercolour, no rays, no sparks."
J = (ed("stump-bare", "stump-3", "On the front of the stump, in the middle below the sawn top, the bark has come off in one large rounded place, as high as the front side and about as wide as half the stump; there the bare wood is smooth, clean, even, pale cream, without cracks, lines or moss. A thin dark edge of bark runs around it.", 1024, 768, (1, 2)) +
  ed("mushroom-1-lit", "mushroom-1-3", LIT, 1024, 768) + ed("mushroom-2-lit", "mushroom-2-3", LIT, 1024, 832) + ed("mushroom-3-lit", "mushroom-3-3", LIT, 1024, 832) +
  ed("turtle-awake", "turtle-3", "The tortoise has just woken up: its head is lifted a little on its neck and looks to the right, the eye is open, dark, round and friendly with a small light in it, and it smiles kindly.", 1152, 768, (1, 2)))
K = (ed("flower-closed", "flower-open-1", "The blossom is closed: a slender pointed bud of folded white petals with a green base at the top of the same stem. The stem and the leaves do not change.", 640, 896, (1, 2)) +
  ed("lantern-dark", "lantern-lit-1", "The light in the small house is out: the window panes are dark, calm blue-grey, and there is no golden light on the wood.", 768, 1024) +
  ed("owl-closed", "owl-open-1", "The owl sleeps: both eyes are closed, the feathered lids are two calm curved lines. Body, beak, feet and branch do not change.", 768, 832))
json.dump(J, open(f"{W}/forest-edit1.json", "w"), indent=1); json.dump(K, open(f"{W}/forest-edit2.json", "w"), indent=1)
