"""The mother of the sky girl. She is drawn from the girl's own bust (mirrored), grown up, so the family is seen at once.
python mama.py base <raw>   > jobs.json     needs <raw>/base/hop.png;  seed 61 was chosen and saved as <raw>/base/mama.png
python mama.py moods <raw>  > jobs.json     the smile is painted only on the part with the face, the blink is drawn by code in mamajoin.py"""
import json, os, sys
from PIL import Image
BASE = 'Edit this drawing of a girl: show her as a grown-up woman of thirty-two, seen from the waist up, still turned in three-quarter view to the left and looking to the left. It is the same person twenty-five years later, drawn by the same hand in the same anime film style: the same large dark-brown eyes, the same tiny nose, the same fine eyebrows, small calm smile and light blush, but an adult: longer slender face, longer neck, grown shoulders, adult proportions with a smaller head. Her straight black hair is long now, with the same soft fringe, loosely tied at the nape and lying over her shoulder. No hair clip, no scarf round the neck, no bag, no jacket. She wears a soft oatmeal-coloured linen blouse with a small round closed collar and a moss-green knitted cardigan. In front of her she holds in both hands two wooden knitting needles with a half-finished rust-red knitted scarf hanging from them. Natural hands with five fingers. Fine dark pencil lines, soft hand-painted gouache colours, plain even light-grey background, no writing.'
SMILE = 'Edit this drawing. Keep the same woman with exactly the same face, same black hair, same clothes, same size and place in the picture, same pencil lines and gouache colours, plain light-grey background. Change only the expression: a warm glad smile, the mouth a little open with a hint of the upper teeth, softly raised cheeks, happy bright eyes. The head does not move.'
HINT = 'Edit this drawing. Keep the same woman with exactly the same face, same black hair, same clothes, same size and place in the picture, same pencil lines and gouache colours, plain light-grey background. Change only the pose of the arms: with her hand on the left she points kindly to the left, the arm stretched out half way to the left, open palm up, five fingers, like showing something to a child. Her other hand holds the rust-red knitting with the needles against her front. She leans forward to the left only a little and looks to the left.'
FACE = (230, 40, 646, 456)
if __name__ == "__main__":
    c, raw = sys.argv[1:3]; os.makedirs(f"{raw}/mama-in", exist_ok=True); q = lambda n: os.path.abspath(f"{raw}/mama-in/{n}.png")
    if c == "base":
        Image.open(f"{raw}/base/hop.png").convert("RGB").crop((226, 30, 646, 547)).transpose(Image.FLIP_LEFT_RIGHT).resize((832, 1024), Image.LANCZOS).save(q("bust"))
        print(json.dumps([dict(id=f"grown-{s}", prompt=BASE, w=832, h=1024, seed=s, ref=[q("bust")]) for s in (61, 62)], indent=1))
    if c == "moods":
        Image.open(f"{raw}/base/mama.png").convert("RGB").crop(FACE).resize((640, 640), Image.LANCZOS).save(q("smile"))
        print(json.dumps([dict(id="smile", prompt=SMILE, w=640, h=640, seed=71, ref=[q("smile")]), dict(id="hint", prompt=HINT, w=832, h=1024, seed=71, ref=[os.path.abspath(f"{raw}/base/mama.png")])], indent=1))
