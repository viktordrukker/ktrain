"""The sky girl runs up the stairs (two steps, eight frames) and comes down again (two steps, eight frames).
python run.py <raw>  > jobs.json      ids up-01..08, down-01..08, made from <raw>/ns/01.png (the standing girl without the loose end of the scarf)"""
import json, os, sys
from hop import KEEP as K0
KEEP = K0.replace("same rust-red knitted scarf", "same rust-red knitted scarf wound as one closed ring round her neck without any loose end")
SC = " The scarf is only a closed ring round the neck, no end hangs down or flies. The girl has exactly two arms and two legs; both legs and both boots are clearly visible and separate. No stairs and no ground in the picture."
A, B = "the leg nearer to us", "the leg farther from us"
def up(f, o, fa, oa):
    return [f"New pose, running up a staircase to the right: {f} has just touched a higher step in front of her with the front of the boot, knee bent at a right angle; {o} is stretched behind and below her on the toes. Upper body leaning forward, elbows bent, {oa} swings forward, {fa} swings back. She looks ahead and up.",
            f"New pose, running up a staircase to the right: her weight sinks onto {f}, which stands under her on the whole boot with the knee deeply bent; {o} is folded behind her with the boot off the ground. Upper body leaning forward, elbows bent, both hands near the waist. She looks ahead and up.",
            f"New pose, running up a staircase to the right: {f} pushes off, almost straight under her, standing on the toes; the knee of {o} is lifted high in front of her to the height of the belt. Upper body leaning forward, elbows bent, {fa} forward, {oa} back. She looks ahead and up.",
            f"New pose, running up a staircase to the right, in the air for a moment: {f} is stretched out behind and below her with the toe pointing down; {o} reaches forward and up with the knee very high and the boot hanging under the knee. Upper body leaning forward, elbows bent, {fa} forward, {oa} back. She looks ahead and up."]
def down(f, o):
    return [f"New pose, walking briskly down a staircase to the right: {f} reaches down in front of her and touches a lower step with the toe, almost straight; {o} is bent and carries her from behind. The back upright, both arms a little out to the sides for balance. She looks down at her feet, eyes lowered.",
            f"New pose, coming down a staircase to the right: her weight lands softly on {f}, which stands under her on the whole boot with a springy bent knee; {o} is behind her with the heel lifted. The back upright, both arms out to the sides for balance. She looks down at her feet, eyes lowered.",
            f"New pose, coming down a staircase to the right: {f} stands straight under her on the whole boot; {o} passes by with the knee slightly bent and the boot just off the ground beside the standing leg. The back upright, arms a little out to the sides. She looks down at her feet, eyes lowered.",
            f"New pose, coming down a staircase to the right: {f} stands under her with a slightly bent knee and lifted heel; {o} swings forward in front of her with the boot in the air, toe pointing down. The back upright, arms out to the sides for balance. She looks down at her feet, eyes lowered."]
na, fr = "the arm nearer to us", "the arm farther from us"
POSE = {f"up-{i:02}": t for i, t in enumerate(up(A, B, na, fr) + up(B, A, fr, na), 1)} | {f"down-{i:02}": t for i, t in enumerate(down(A, B) + down(B, A), 1)}
POSE["land-10"] = "New pose: she has just landed on both feet and springs softly: knees bent, both boots flat on the ground close together, hips a little lower and back, the upper body leaning a little forward, both arms a little out to the sides with open hands. She stands, she does not walk."
FLAT = " Both boots stand side by side on the floor with the whole sole flat on it, under her hips; both knees are bent equally and point to the right. No foot is lifted, no boot shows its sole. This is a small squat on two feet, not a step."
POSE["two-10"] = "New pose: a half squat on two feet, like a soft landing: hips a little lower and back as if sitting down on a stool, the upper body leaning a little forward, arms a little out to the sides with open hands." + FLAT
POSE["crouch-04"] = "New pose: a half squat on two feet just before a jump, like a spring: hips lower and back as if sitting down on a low stool, the upper body leaning forward, both arms straight and stretched back behind her." + FLAT
SEED = {}
if __name__ == "__main__":
    print(json.dumps([dict(id=k, prompt=KEEP + p + SC, w=832, h=1024, seed=SEED.get(k, 21), ref=[os.path.abspath(f"{sys.argv[1]}/ns/01.png")]) for k, p in POSE.items()], indent=1))
