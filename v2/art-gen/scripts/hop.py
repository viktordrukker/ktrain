"""The hop of the sky girl: twelve frames on one canvas.
python hop.py stand <raw>  > jobs.json   the standing pose with free hands, made from <raw>/base/sky.png
python hop.py poses <raw>  > jobs.json   the other poses, made from <raw>/base/hop.png (the chosen standing pose)"""
import json, os, sys

KEEP = ("Edit this drawing. The same girl with the same face, same black bob hair with a small yellow hair clip, same rust-red knitted scarf, same ochre jacket, same green trousers, same brown laced boots and the same closed brown leather shoulder bag, "
        "same body proportions and same size, same fine dark pencil lines and soft hand-painted gouache colours, seen in three-quarter view facing right, plain even light-grey background without any shadow or ground. ")
STAND = KEEP + "Change only this: both hands are empty, there is no paper crane and there are no books. The bag is closed and hangs at her left hip behind her. Both arms hang down relaxed at her sides with natural hands with five fingers. She stands straight with both feet flat side by side, whole figure visible from head to boots."
POSE = {
 "04": "New pose: she crouches low before a jump, both knees deeply bent, the upper body leaning forward, both arms stretched straight back behind her, both boots flat on the ground, looking ahead to the right.",
 "05": "New pose: she pushes off for a jump to the right, the whole body stretched in one long slanting line leaning forward, legs straight behind, only the toes of both boots touch the ground, both arms swinging forward and up.",
 "06": "New pose: she is jumping up in a hopscotch hop to the right, one leg stretched straight down below her with the toes pointing down, the other knee pulled up high in front with the boot off the ground, arms out to the sides for balance.",
 "07": "New pose: she is at the highest point of a hop in the air, floating, both knees softly bent and pulled up, boots in the air, arms spread wide, the ends of the scarf and her hair fly upwards.",
 "08": "New pose: she is coming down from a hop to the right, one leg reaching down and forward to the right with the toes pointing to the ground, the other leg bent behind her, arms spread out, the ends of the scarf and her hair fly upwards.",
 "09": "New pose: she has just landed on one foot after a hop, the standing leg bent at the knee with the boot flat on the ground, the other foot lifted behind her, arms out to the sides for balance, the ends of the scarf still fly upwards.",
 "10": "New pose: she has just landed on both feet after a hop, both boots flat on the ground a little apart, knees half bent, the upper body leaning slightly forward, arms a little out to the sides and forward.",
 "12": "New pose: she stands straight on both feet and rejoices, both arms raised joyfully with bent elbows, hands in small happy fists at the height of her shoulders.",
}
SEED = {}
if __name__ == "__main__":
    c, raw = sys.argv[1:3]
    if c == "stand": print(json.dumps([dict(id=f"stand-{s}", prompt=STAND, w=832, h=1024, seed=s, ref=[os.path.abspath(f"{raw}/base/sky.png")]) for s in (21, 22)], indent=1))
    if c == "poses": print(json.dumps([dict(id=k, prompt=KEEP + p, w=832, h=1024, seed=SEED.get(k, 21), ref=[os.path.abspath(f"{raw}/base/hop.png")]) for k, p in POSE.items()], indent=1))
