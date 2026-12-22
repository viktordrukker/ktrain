"""Pieces for the valley and things for the experiments and the shop, named by picture id. python extras.py valley|things > jobs.json"""
import json, sys
from words import STYLE, TAIL, A
VALLEY = {
 "1f33b": "One tall sunflower with a big yellow head, a straight green stem and large leaves.", "1f339": "A small round rose bush with green leaves and six red roses.", "1f33c": "A clump of five white daisies with yellow centres, green stems and leaves.",
 "1fabb": "One violet-blue hyacinth flower with a dense flower spike, long green leaves and its round bulb below.", "1f332": "One tall green pine tree with a brown trunk and visible roots.", "1f344": "A group of three red-capped mushrooms with white dots and white stems, with a little moss at the foot.",
 "1fab5": "One short fallen tree log lying on its side with rough bark and visible growth rings on the sawn end.", "1f407": "A small young grey-brown rabbit with upright ears standing on four paws, seen from the side" + A, "1f411": "A white woolly sheep ewe with a dark face standing, seen from the side" + A,
 "1f404": "A brown and white cow with her head lowered to graze, seen from the side, four legs" + A, "1f40e": "A chestnut mare horse with a dark mane galloping, seen from the side, four legs, smooth plain belly" + A, "1f69c": "A green farm tractor with two big rear wheels and two small front wheels, a cabin, without any labels or badges, seen from the side and front.",
 "1f6dd": "A wooden playground slide with a ladder with handrails at the back and one smooth red chute down to the ground, seen from the side.", "1f3a0": "A small merry-go-round with a striped red and cream round roof, a round wooden platform and one single white wooden horse on a pole.",
 "1f3e1": "A cosy white cottage with a red tiled roof, a wooden door, and a small front garden with flower beds and a low wooden fence.", "26f2": "A round stone fountain with two bowls and clear water flowing down.", "1f6d6": "A small round clay hut with a thick straw roof and a wooden door.",
 "1f9fa": "A closed wicker picnic basket with a handle and a red checked cloth peeking out.", "1fa91": "One plain wooden chair with a straight back and four legs, seen from the front and side.", "1f54a": "A white dove flying with both wings spread, seen from the side" + A,
 "1f33f": "One green fern plant with several feathery fronds growing from one root.", "1f40c": "A garden snail with a brown spiral shell and two eye stalks crawling, seen from the side.", "26f5": "A small wooden sailing boat with one mast and two plain white sails, seen from the side, whole hull visible.",
 "26fa": "An orange canvas camping tent with its entrance open, seen from the front and side.", "1f3d5": "A tiny campsite: a green canvas tent beside a small campfire ring of stones with a small fire and two logs to sit on.", "1f43f": "A red squirrel with a big bushy tail sitting upright and holding one hazelnut in its front paws, seen from the side" + A,
 "1f98c": "A brown deer with branched antlers standing, seen from the side, four legs" + A, "1f415": "A black and tan friendly female dog standing on four legs, seen from the side, smooth plain belly" + A, "1f408": "A ginger striped cat walking, seen from the side, four legs, one tail" + A, "1f33e": "A small sheaf of five golden ears of wheat with stems and leaves.",
}
THINGS = {
 "1f511": "One old brass key with a round bow, lying diagonally.", "1f944": "One plain silver soup spoon, lying diagonally.", "1f9e6": "A pair of two woollen socks with blue and cream stripes.", "1f9ca": "One clear pale-blue ice cube with smooth edges and a few drops of water.",
 "1faa8": "One smooth grey river stone with fine speckles.", "1fa99": "One round golden coin with a raised rim and a simple embossed sun in the middle, without any letters or numbers, seen from the front.", "270f": "One yellow wooden pencil with a sharp dark tip and a pink eraser, plain without any writing, lying diagonally.",
 "1f950": "One golden-brown croissant.", "1f366": "One swirl of white soft ice cream in a crisp wafer cone, upright.", "1f4d6": "One open book lying flat with completely blank empty cream pages and a blue cover, no pictures, seen from the front and above.",
 "1f9f8": "One plain light-brown plush teddy bear with button eyes and stitched seams sitting, seen from the front, without clothes and without labels.", "1f35e": "One rectangular loaf of white bread with a golden crust and one cut slice in front of it.",
 "1f50d": "One magnifying glass with a round lens, a brass ring and a wooden handle, lying diagonally.", "1f916": "One small friendly garden robot of an original design: a rounded sage-green metal watering-can shaped body, a lantern-like head with two round amber lens eyes, a small leaf-shaped antenna, two arms and two short legs, standing, seen from the front.",
 "1f331": "One small green seedling with two leaves growing from a small heap of dark soil.",
}
SEED = {}  # second tries
if __name__ == "__main__":
    print(json.dumps([dict(id=k, prompt=STYLE + p.rstrip(".") + "." + TAIL, w=512, h=512, seed=SEED.get(k, 41)) for k, p in dict(valley=VALLEY, things=THINGS)[sys.argv[1]].items()], indent=1))
