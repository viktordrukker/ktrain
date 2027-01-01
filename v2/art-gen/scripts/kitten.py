"""Jobs for the kitten (forest/kitten). python kitten.py <work dir> <style picture> : writes kitten-base.json; the poses follow in kittenposes.py"""
import json, os, sys
W, STYLE = sys.argv[1:3]
WALL = " He is alone on one completely flat, even, plain lilac background of colour #C8A8F0, no floor, no shadow, no gradient, no light beams, nothing else. The whole animal with ears and tail is inside the picture with free space around it. No text."
CAT = ("a very young kitten with real kitten proportions: a big round soft head, short rounded ears, a small compact fluffy body, short soft legs with round paws, a fluffy medium-long tail with a rounded tip. Cream-white fur; warm apricot patches: both ears with the top of the head, a saddle on the back, and the tail with a cream tip. "
       "Big round friendly grey-green eyes with a soft light in them, a tiny pink nose, a small closed smiling mouth, no teeth, no claws, no collar, no clothes")
DRAW = "Hand-painted character art from a warm hand-drawn 2D anime feature film: thin delicate dark-brown pencil lines, soft watercolour and gouache shading, gentle pastel colours, gentle daylight. Use only the drawing style and the line of image 1, not its content. "
if __name__ == "__main__":
    json.dump([dict(id=f"kitten-base-{s}", w=960, h=768, seed=s, ref=[os.path.abspath(STYLE)], prompt=DRAW + "One small kitten, " + CAT + ". He stands calmly on all four paws in exact side view, facing right, seen at his own height, the tail raised in a soft curve, looking ahead to the right, his face a little turned to us." + WALL) for s in (1, 2, 3)], open(f"{W}/kitten-base.json", "w"), indent=1)
