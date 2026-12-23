"""The hop of the sky girl: twelve frames on one canvas.
python hop.py stand <raw>  > jobs.json   the standing pose with free hands, made from <raw>/base/sky.png
python hop.py poses <raw>  > jobs.json   the other poses, made from <raw>/base/hop.png (the chosen standing pose)"""
import json, os, sys

KEEP = ("Edit this drawing. The same girl with the same face, same black bob hair with a small yellow hair clip, same rust-red knitted scarf, same ochre jacket, same green trousers, same brown laced boots and the same closed brown leather shoulder bag, "
        "same body proportions and same size, same fine dark pencil lines and soft hand-painted gouache colours, seen in three-quarter view facing right, plain even light-grey background without any shadow or ground. ")
STAND = KEEP + "Change only this: both hands are empty, there is no paper crane and there are no books. The bag is closed and hangs at her left hip behind her. Both arms hang down relaxed at her sides with natural hands with five fingers. She stands straight with both feet flat side by side, whole figure visible from head to boots."
POSE = {
 "04": "New pose: she bends her knees before a jump, half squatting, both boots standing flat on the ground side by side with the heels down, the back leaning forward, both arms stretched straight back behind her, the head stays in the same three-quarter view as before.",
 "05": "New pose: she takes off for a hop, stretched on the very tips of her toes, both legs almost straight and close together, heels lifted high, the body long and leaning a little forward to the right. Both arms swing forward with bent elbows, hands closed in loose fists at the height of her chest. The face stays in the same three-quarter view as before, both eyes visible.",
 "06": "New pose: she hops on one leg like in hopscotch, just off the ground. The leg farther from us is almost straight and points down with the toe of the boot down. The leg nearer to us is bent at the knee, the knee points forward to the right, the lower leg is folded back under her, only one boot is seen on it, behind her at the height of the knee. The girl has exactly two legs and two boots. Arms spread out to the sides. The face stays in the same three-quarter view as before, both eyes visible.",
 "07": "New pose: she is at the highest point of a hop in the air, both knees softly bent, both boots visible in the air under her, arms spread wide. The scarf has only one long end and this end flies up behind her to the left in the wind; nothing of the scarf hangs down in front, the front of the ochre jacket is free. Her hair lifts a little at the back.",
 "08": "New pose: she is coming down from a hop, in the air. The leg nearer to us is almost straight and reaches down under her with the toe pointing to the ground, the other leg is bent with the boot behind her at the height of the knee. Both boots are visible. Arms spread out a little. Her neat bob hair lifts a little, no single loose strands. The scarf has only one long end and this end flies up behind her to the left in the wind; nothing of the scarf hangs down in front, the front of the ochre jacket is free.",
 "09": "New pose: she has just landed on one foot after a hop, the standing leg bent at the knee with the boot flat on the ground, the other foot lifted behind her at the height of the knee, arms out to the sides for balance. The scarf has only one long end and this end flies up behind her to the left in the wind; nothing of the scarf hangs down in front, the front of the ochre jacket is free.",
 "10": "New pose: she stands on both feet with the knees a little bent, as after a small jump. Both boots stand flat on the ground next to each other with heels and soles down, the legs together. The back almost straight, both arms a little out to the sides for balance. She is standing, not walking and not in the air.",
 "12": "New pose: she stands straight on both feet and rejoices, both arms raised joyfully with bent elbows, hands in small happy fists at the height of her shoulders.",
}
SEED = {"04": 22, "05": 23, "06": 23, "07": 22, "08": 22, "09": 22, "10": 22}
if __name__ == "__main__":
    c, raw = sys.argv[1:3]
    if c == "stand": print(json.dumps([dict(id=f"stand-{s}", prompt=STAND, w=832, h=1024, seed=s, ref=[os.path.abspath(f"{raw}/base/sky.png")]) for s in (21, 22)], indent=1))
    if c == "poses": print(json.dumps([dict(id=k, prompt=KEEP + p, w=832, h=1024, seed=SEED.get(k, 21), ref=[os.path.abspath(f"{raw}/base/hop.png")]) for k, p in POSE.items()], indent=1))
