"""The mother of the sky girl, four calm frames. The girl's picture is given so that hair, eyes and brush are the same family.
python mama.py base <raw>  > jobs.json      python mama.py moods <raw> > jobs.json  (needs the chosen <raw>/base/mama.png)"""
import json, os, sys
BASE = ("Draw a new character in exactly the same drawing style as this picture: the mother of this girl, a grown woman of thirty-three, seen from the waist up, turned in three-quarter view to the left and looking to the left. "
        "She has the same straight black hair as the girl, but long, loosely tied at the nape with a few strands falling free, the same dark-brown almond eyes, a warm gentle face of an adult with a small quiet smile, natural adult proportions. "
        "She wears simple home clothes: a soft oatmeal-coloured linen blouse with long sleeves and a closed round collar, a plain moss-green knitted cardigan. In both hands in front of her she holds a half-finished rust-red knitted scarf on two wooden knitting needles. Natural hands with five fingers. "
        "Fine dark pencil lines, soft hand-painted gouache colours, plain even light-grey background, no shadow, no girl, no writing.")
KEEP = "Edit this drawing. Keep the same woman with the same face, same hair, same clothes, same place and size in the picture, same pencil lines and paint style, plain light-grey background. "
MOODS = {"hint": KEEP + "Change only this: she leans a little forward to the left and points kindly to the left with one open hand, the arm half stretched out, five fingers. The other hand holds the rust-red knitting against her. She looks to the left.",
         "smile": KEEP + "Change only the face: a warm happy smile with the mouth a little open and soft raised cheeks, eyes bright.",
         "blink": KEEP + "Change only the eyes: both eyes are gently closed as in a blink, calm face, same small quiet smile."}
if __name__ == "__main__":
    c, raw = sys.argv[1:3]
    if c == "base": print(json.dumps([dict(id=f"base-{s}", prompt=BASE, w=832, h=1024, seed=s, ref=[os.path.abspath(f"{raw}/base/sky.png")]) for s in (41, 42)], indent=1))
    if c == "moods": print(json.dumps([dict(id=k, prompt=p, w=832, h=1024, seed=41, ref=[os.path.abspath(f"{raw}/base/mama.png")]) for k, p in MOODS.items()], indent=1))
