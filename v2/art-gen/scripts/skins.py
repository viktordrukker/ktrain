"""Three outfits for every hero. The finished hero is edited (clothes and one thing only), then the head of the old picture is laid back, so face and moods stay the same.
python skins.py jobs <raw dir> [hero]  > jobs.json   needs <raw>/base/<hero>.png
python skins.py join <raw dir> <out dir> <hero>      <raw>/skins/<hero>-<n>.png + <raw>/mood -> <hero>-<n>-<mood>.webp"""
import json, os, sys

ONE = ("Edit this drawing. Keep the same child with exactly the same face, same black hair, same head, same pose, same arms, same hands with five fingers, same height and same place in the picture, "
       "same fine dark pencil lines and soft hand-painted gouache colours, plain even light-grey background without shadow. Change only the clothes and the thing in the hand. ")
END = " Muted natural colours, matte cloth, nothing shiny, no letters, no logos."
SKINS = {
 "sky": [ONE + "She now wears a loose knee-length raincoat of matte sage-green waxed cotton with wooden buttons, a soft hood lying down on her back and a cream lining, brown trousers and tall dark-blue rubber boots. No scarf, no bag, no books. "
               "On the open palm on the right she holds, instead of the paper crane, a small diamond-shaped paper kite in warm red and cream with a short ribbon tail, no bigger than her face. Her other hand rests on the front of the raincoat holding a small wooden spool of string." + END,
         ONE + "She now wears a short brown leather flying jacket with a wide sheepskin collar and a zip, a pair of round brass flying goggles hanging round her neck on a strap, dark-blue trousers with knee pockets and high laced brown boots. No scarf. She keeps the brown shoulder bag, without books. "
               "On the open palm on the right she holds, instead of the paper crane, a small light wooden model glider with cream paper wings, no bigger than her face." + END,
         ONE + "She now wears a festive knee-length coat of dark cherry-red wool with a small standing collar, with cream and gold-ochre thread embroidery of leaves and small birds along the front edges, the cuffs and the hem, a woven belt, cream wool trousers and soft brown embroidered boots. No scarf, no bag, no books. "
               "On the open palm on the right she holds, instead of the paper crane, a small round paper lantern with a warm soft light. Her other hand rests on the belt." + END],
}
SIZE = {"steppe": (1152, 1024), "cubs": (1024, 1024), "sound": (1024, 1024), "spark": (896, 832)}
SEED = {}

if __name__ == "__main__":
    c, raw = sys.argv[1:3]
    if c == "jobs":
        print(json.dumps([dict(id=f"{k}-{n}", prompt=p, w=SIZE.get(k, (704, 1024))[0], h=SIZE.get(k, (704, 1024))[1], seed=SEED.get(f"{k}-{n}", 11), ref=[os.path.abspath(f"{raw}/base/{k}.png")])
                          for k, ps in SKINS.items() if len(sys.argv) < 4 or k in sys.argv[3].split(",") for n, p in enumerate(ps, 1)], indent=1))
