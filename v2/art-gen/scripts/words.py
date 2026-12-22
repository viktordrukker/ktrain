"""Pictures for the words of the reading game, named by the picture id in src/data/content.json. python words.py > jobs.json"""
import json, os
STYLE = "Prop and animal design sheet drawing for a hand-drawn 2D anime feature film, opaque gouache colours, fine dark-brown pencil lines, rich hand-painted detail, soft natural colours, soft daylight. "
TAIL = " One single subject, whole, large and centred, on a completely plain even light-cream background, no ground, no shadow on the background, nothing else, no border, no writing."
A = ", realistic animal with natural proportions and a calm look, whole body from nose to tail"
W = {
 "1f994": "A hedgehog standing, seen from the side" + A, "1f431": "A grey tabby cat sitting" + A, "1f3e0": "A small wooden house with a red tiled roof, a door, one window and a chimney.",
 "1f9c3": "A small carton of orange juice with a picture of an orange on it and a straw.", "1f981": "A male lion with a big brown mane standing" + A, "1f433": "A blue whale seen from the side with a small fountain of water above its back" + A,
 "1f9c0": "A wedge of yellow cheese with round holes.", "26bd": "A football ball with black and white patches.", "1fab2": "A big shiny green beetle with six legs seen from above.",
 "1f418": "A grey elephant with a long trunk and tusks standing, seen from the side" + A, "1f42f": "A striped orange tiger standing" + A, "1fad3": "A round golden flatbread from a clay oven with a stamped pattern in the middle and sesame seeds.",
 "1f370": "A whole round layered cake with cream and strawberries on a plate, one slice cut out.", "1f469": "A young mother, grown-up woman with long brown hair in a loose braid, a green cardigan and a kind smile, half-length portrait.",
 "1f468": "A young father, grown-up man with short dark hair, a short beard, a blue checked shirt and a kind smile, half-length portrait.", "1f989": "A brown owl with big orange eyes sitting upright" + A, "1f41f": "A silver-blue river fish seen from the side" + A,
 "1f98a": "A red fox with a white chest standing, seen from the side, with exactly one bushy tail with a white tip" + A, "1f319": "A golden crescent moon.", "1f986": "A mallard duck with a green head standing, seen from the side" + A, "1f430": "A brown hare with long ears sitting" + A,
 "1f348": "A round pale-green netted melon with one cut slice beside it.", "1f95a": "One light-brown chicken egg standing upright.", "1f992": "A giraffe standing" + A, "1f993": "A zebra mare standing, seen from the side, smooth belly line" + A,
 "1f413": "A rooster with a red comb and a long dark-green tail standing, seen from the side" + A, "1f41d": "A striped honey bee with see-through wings seen from the side" + A, "1f43c": "A black and white giant panda sitting" + A,
 "1f34c": "One ripe yellow banana.", "1f349": "A cut half of a striped green watermelon with red flesh and black seeds, and one slice.", "1f352": "Two dark-red cherries on joined stems with one leaf.", "1f34b": "One yellow lemon with a green leaf.",
 "1f350": "One green-yellow pear with a stem and a leaf.", "1f682": "A green steam locomotive with a red front and a coal tender, seen from the side.", "1f388": "One red round balloon on a string.", "1f337": "One red tulip with stem and leaves.",
 "1f31e": "A big warm yellow sun disc with painted rays around it, no face.", "2b50": "One golden five-pointed star.", "2602": "One open red umbrella with a wooden curved handle.", "1fad6": "A blue enamel teapot with a lid, a spout and a handle.",
 "1f43b": "A brown bear standing on four legs" + A, "1f427": "A black and white penguin standing" + A, "1f42c": "A grey dolphin leaping, seen from the side" + A, "1f6a2": "A steamship with a dark-blue hull, white decks and a red funnel, seen from the side.",
 "1f428": "A grey koala with big round ears holding on to a short branch" + A, "1f697": "A small red family car with four wheels, seen from the side and front.", "1f34e": "One red apple with a stem and a leaf.", "1f680": "A white space rocket with red nose and red fins standing upright.",
 "1f333": "One big leafy green oak tree with a thick trunk.", "1f308": "A wide rainbow arch with clear colour bands from red to violet.", "1f436": "A brown and white friendly dog standing" + A, "1f42e": "A black and white cow standing, seen from the side" + A,
 "1f95b": "A clear glass full of white milk next to a glass milk bottle.", "1f434": "A brown mare horse with a dark mane standing, seen from the side, smooth belly line" + A, "1f98b": "An orange and black butterfly with open wings seen from above.", "1f438": "A green frog sitting" + A,
 "1f345": "One ripe red tomato with a green stem.", "1f68c": "A yellow city bus with big windows, seen from the side and front.", "2708": "A white passenger aeroplane flying, seen from the side.", "1f425": "A fluffy yellow chick, a baby chicken, standing" + A,
 "1f347": "One bunch of purple grapes with a leaf.", "1f955": "One orange carrot with green leaves.", "1f353": "One red strawberry with green leaves.", "1f681": "A red helicopter with a big rotor and a tail rotor, seen from the side.",
 "26c4": "A snowman made of three snowballs with a carrot nose, coal buttons, a scarf and stick arms.", "1f422": "A land turtle with a high patterned shell walking" + A, "1f33d": "One ear of yellow corn with green husk leaves.", "1f435": "A small brown monkey with a long tail sitting" + A,
 "1f6b2": "A blue bicycle with two wheels, seen exactly from the side.", "1f437": "A pink pig with a curly tail standing, seen from the side" + A, "1fa81": "A red and yellow diamond-shaped kite with a long ribbon tail.", "1f41e": "A red ladybug with black spots, six short legs, seen from above and slightly from the side.",
}
if __name__ == "__main__":
    c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/data/content.json")))
    need = {r["emoji"] for v in c["languages"].values() for r in v["read"]}; assert need == set(W), need ^ set(W)
    print(json.dumps([dict(id=k, prompt=STYLE + p.rstrip(".") + "." + TAIL, w=512, h=512, seed=31) for k, p in W.items()], indent=1))
