"""More of the kitten: python kittenmore.py <jobs dir>     small changes of the finished sitting or standing kitten, so that coat, face and size stay"""
import json, sys
SIT, STAND = "ref/kitten-sit-done.png", "ref/kitten-stand-done.png"
KEEP = " Everything else stays exactly the same: the same kitten, the same drawing style, the same coat with the same orange patches and the striped tail with a white tip, the same size and place. Exactly four paws, one tail. Soft pencil lines, hand-painted gouache colours. Flat even lilac background, no shadow, no other things. No text."
P = {
 "meow": (SIT, "Change only its mouth: the kitten calls softly, its small mouth is open a little, pink inside, no teeth; its chin is lifted a little."),
 "meow-b": (SIT, "Change only its mouth: the kitten meows, calling its friend: its mouth is wide open in a small round o, soft pink inside, the chin down."),
 "scratch-1b": ("ref/kitten-scratch-2-clean.png", "Change only its front paws and its gaze: both front legs are stretched up higher, to the height of its ears, far out to the right of its face, and it looks up at its paws with a big round gentle eye. The hind legs, the back and the one raised tail stay."),
 "yarn-1b": ("ref/kitten-yarn-1-clean.png", "Change only its eye and mouth: a big round wide open gentle grey eye with a soft highlight, looking curious and glad, a soft small smile. The coat on the hind leg is plain white."),
 "yarn-2b": ("ref/kitten-yarn-2-clean.png", "Change only its eye and mouth: a big round wide open gentle grey eye with a soft highlight, looking curious and glad, a soft small smile. The front leg is plain white."),
 "joy-3": (STAND, "Change its pose: the kitten rears up for joy on both hind legs, body slanting up to the right, both front paws lifted in the air in front of its chest, tail straight up, bright round eyes, a happy smile with closed mouth. All four legs are plain white."),
 "joy-4": (STAND, "Change its pose: the kitten comes down from a happy hop: both front paws stand on the floor, its back slants up to the lifted hind legs, tail straight up, eyes closed in a happy smile. All four legs are plain white."),
 "peek": (SIT, "Change only its front legs: both front paws are lifted and rest side by side in front of its chest, bent down at the wrist, as on the edge of a basket which is not drawn; it looks ahead, curious, ears up."),
 "pet": (SIT, "Change only its head: the kitten is being stroked, it has lifted its chin and pushes its head up with pleasure, both eyes closed in a happy smile, ears a little to the sides."),
 "wash-1": (SIT, "Change only its near front leg: the kitten has lifted that paw to its mouth and licks it with the tip of a small pink tongue, eyes half closed; the other front paw stands."),
 "wash-2": (SIT, "Change only its near front leg and the tilt of its head: the kitten wipes its cheek and ear with the lifted bent front paw, head bent down a little, eyes closed; the other front paw stands."),
 "scratch-1": (STAND, "Change its pose: the kitten stands upright on both hind legs, seen from the side, and stretches both front paws up high in front of it against a tree which is not drawn, looking up; its tail hangs behind it."),
 "scratch-2": (STAND, "Change its pose: the kitten stands upright on both hind legs, seen from the side, back a little bent, both front paws in front of its chest as it pulls them down along a tree which is not drawn; its tail hangs behind it."),
 "joy-1": (STAND, "Change its pose: the kitten is full of joy, its front legs are bent low, its seat and tail are up in the air, ready to play, looking ahead with bright eyes."),
 "joy-2": (STAND, "Change its pose: the kitten hops for joy, all four soft paws off the ground, its back a little arched, tail straight up, a happy smile with closed mouth."),
 "yarn-1": (STAND, "Change its pose: the kitten sits in side view facing right and reaches forward with one lifted front paw, toes spread, to tap a ball which is not drawn, looking down at it, curious."),
 "yarn-2": (STAND, "Change its pose: the kitten lies on its belly in side view facing right, both front paws stretched forward around a ball which is not drawn, head low, looking at it, tail up."),
}
AYA = "This is a finished picture of a girl. Change only one thing: both her eyes are gently closed, two calm soft curved dark lines with lashes, as when she blinks. Everything else stays exactly the same: face, hair, clip, scarf, clothes, bag, hands, the same place and size. Fine dark pencil lines, soft hand-painted gouache colours. Flat even light-grey background. No text."
if __name__ == "__main__":
    out = [dict(id=f"kittenm-{k}-{s}", w=960, h=768, steps=4, seed=s, ref=[r], prompt="This is a finished picture of a small ginger and white kitten. " + t + KEEP) for k, (r, t) in P.items() for s in (1, 2)] + [dict(id="ayas-blink-1", w=832, h=1024, steps=4, seed=1, ref=["ref/aya.png"], prompt=AYA)]
    json.dump(out, open(f"{sys.argv[1]}/kitten-more.json", "w"), indent=1)
