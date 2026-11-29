"""Build tight cuts: list of (clip, start, end) segments + captions as (png, y, seg_from, seg_to_exclusive or None, offset)."""
import subprocess, os
S = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(S, "clips")
ENC = "-c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart".split()

def build(name, segs, caps):
    inputs, fc, labels = [], [], []
    for i, (clip, a, b) in enumerate(segs):
        inputs += ["-i", os.path.join(C, clip + ".mp4")]
        fc.append(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30[v{i}];[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    starts, t = [], 0.0
    for clip, a, b in segs:
        starts.append(t); t += b - a
    total = t
    fc.append("".join(labels) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
    cur = "v"
    for k, (png, y, t0, t1) in enumerate(caps):
        idx = len(segs) + k
        inputs += ["-i", os.path.join(S, png)]
        t1 = total if t1 is None else t1
        fc.append(f"[{cur}][{idx}:v]overlay=0:{y}:enable='gte(t,{t0:.2f})*lt(t,{t1:.2f})'[c{k}]")
        cur = f"c{k}"
    out = os.path.join(S, "final", name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                    "-map", f"[{cur}]", "-map", "[a]", *ENC, out], check=True)
    print(name, round(total, 2), "s; segment starts:", [round(s, 2) for s in starts])
    return starts, total

# V1: hook (countdown kept), kitchen puppies charge, beagle pounce
build("V1_dog_moms", [("V1A6", 0.3, 5.9), ("V1B", 1.9, 3.85), ("PATIO", 1.0, 4.9), ("V1C", 2.0, 4.0)],
      [("c1a.png", 150, 0, 11.45), ("c1b.png", 760, 11.45, None)])
# V2: puppy walks in -> play bow, pounce, carry, flop
build("V2_christmas_gift", [("V2EXT_c", 1.0, 4.0), ("V2H3_chase_c", 0.0, 2.05), ("V2FWD_c", 0.0, 2.8), ("V2U1", 1.5, 4.9), ("V2U2", 1.4, 4.1), ("V2U3", 0.8, 5.0)], [("c2.png", 150, 0, None)])
# V3: door -> golden sniffs/noses snake, then catch-up near snowman
build("V3_snow_golden", [("V3d", 0.2, 5.0)], [("c3.png", 150, 0, None)])
# V4: concept / vs / product montage
st, tot = build("V4_concept_vs_product",
      [("V4A2", 0.0, 1.1), ("V4A2", 2.1, 2.6), ("V4A2", 3.9, 4.9), ("V4B", 0.0, 1.1), ("V4B", 1.9, 3.3),
       ("V4C", 0.9, 2.1), ("V4C", 3.2, 3.9), ("V4D2", 0.3, 1.8), ("V4E", 1.3, 4.0)],
      [("c4a.png", 360, 0, 2.6), ("c4b.png", 230, 2.6, 5.1), ("c4c.png", 360, 5.1, 9.1), ("c4d.png", 360, 9.1, None)])
# V5: box toss + unbox to nose, carpet run past lens, mouth close-up
build("V5_dog_parents", [("V5A3", 0.6, 4.4), ("V5B", 2.3, 3.95), ("V5C", 0.0, 2.2)],
      [("c5a.png", 200, 0, 3.8), ("c5b.png", 200, 3.8, 5.45), ("c5c.png", 200, 5.45, None)])
