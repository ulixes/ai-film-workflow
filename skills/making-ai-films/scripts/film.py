"""The free video work of a film. Needs ffmpeg and ffprobe.

    python3 film.py compare output/scene1/reference.mp4 drafts/scene1_v1.mp4
    python3 film.py strip output/scene1/reference.mp4
    python3 film.py join drafts/scene1_v1.mp4 drafts/scene2_v1.mp4 -o film_v1.mp4
    python3 film.py cut drafts/scene1_v1.mp4 5.2 6.1 -o drafts/scene1_v1_cut.mp4
    python3 film.py reveal closed.png open.png -o drafts/scene5_a.mp4 --seconds 9 --hold 2

compare   writes <draft>_compare.mp4 (blockout left, draft right) and <draft>_compare.jpg, a sheet of
          moments to look at.
strip     writes <clip>_strip.jpg, six stills of every second, one row per second. It shows what happens
          between the stills of the other sheets.
join      puts every clip in one size and frame rate, adds silence where a clip has no sound, fades the
          sound for 30 ms at each cut so nothing clicks, and prints when each scene starts.
cut       takes out the part between two seconds.
reveal    a line of light moves over the first picture and uncovers the second one behind it. The two
          pictures have to line up exactly.
"""
import argparse
import json
import math
import os
import subprocess
import sys

FADE = 0.03


def ffmpeg(*words):
    done = subprocess.run(["ffmpeg", "-v", "error", *words], capture_output=True, text=True)
    if done.returncode:
        sys.exit("ffmpeg stopped:\n" + done.stderr.strip()[-1500:])


def probe(path):
    if not os.path.isfile(path):
        sys.exit(f"{path} does not exist")
    done = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                           "stream=codec_type,width,height,duration:format=duration", "-of", "json", path],
                          capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{path} is not a video ffprobe can read")
    data = json.loads(done.stdout)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    if video is None:
        sys.exit(f"{path} has no picture")
    return {"path": path, "w": video["width"], "h": video["height"],
            "seconds": float(video.get("duration") or data["format"].get("duration") or 0),
            "sound": any(s["codec_type"] == "audio" for s in data["streams"])}


def fit(clip, w, h):
    """Fill the frame when the shapes are nearly the same, otherwise show all of it with bars."""
    if abs(clip["w"] * h / (clip["h"] * w) - 1) < 0.03:
        return f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    return f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"


def is_new(path):
    if os.path.exists(path):
        sys.exit(f"{path} exists already. Give the new file its own version number.")


def join(args):
    clips = [probe(p) for p in args.clips]
    is_new(args.out)
    if args.size:
        w, h = (int(n) for n in args.size.lower().split("x"))
    else:
        biggest = max(clips, key=lambda c: c["w"] * c["h"])
        w, h = biggest["w"], biggest["h"]
    steps, inputs = [], []
    for i, c in enumerate(clips):
        inputs += ["-i", c["path"]]
        end = c["seconds"]
        steps.append(f"[{i}:v]{fit(c, w, h)},setsar=1,fps={args.fps},format=yuv420p[v{i}]")
        source = f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad" if c["sound"] else "anullsrc=r=48000:cl=stereo"
        steps.append(f"{source},atrim=0:{end:.6f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={FADE},"
                     f"afade=t=out:st={max(0, end - FADE):.6f}:d={FADE}[a{i}]")
    steps.append("".join(f"[v{i}][a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]")
    ffmpeg("-n", *inputs, "-filter_complex", ";".join(steps), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", args.out)
    at = 0.0
    for c in clips:
        note = "" if c["sound"] else "  (no sound in this clip)"
        print(f"{at:7.2f} s  {os.path.basename(c['path'])}  {c['seconds']:.2f} s{note}")
        at += c["seconds"]
    film = probe(args.out)
    print(f"{args.out}: {film['w']}x{film['h']}, {film['seconds']:.2f} s")
    if abs(film["seconds"] - at) > 0.25:
        sys.exit(f"The film should be {at:.2f} s long. Check the clips.")


def cut(args):
    clip = probe(args.clip)
    is_new(args.out)
    keep = [(a, b) for a, b in ((0, args.start), (args.end, clip["seconds"])) if b - a > 0.02]
    if not 0 <= args.start < args.end or not keep or args.start >= clip["seconds"]:
        sys.exit(f"Nothing to keep or nothing to cut: the clip is {clip['seconds']:.2f} s long.")
    steps = []
    for i, (a, b) in enumerate(keep):
        steps.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
        if clip["sound"]:
            steps.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={FADE},"
                         f"afade=t=out:st={max(0, b - a - FADE):.6f}:d={FADE}[a{i}]")
    pads = "".join(f"[v{i}]" + (f"[a{i}]" if clip["sound"] else "") for i in range(len(keep)))
    sound = 1 if clip["sound"] else 0
    steps.append(f"{pads}concat=n={len(keep)}:v=1:a={sound}[v]" + ("[a]" if sound else ""))
    ffmpeg("-n", "-i", args.clip, "-filter_complex", ";".join(steps), "-map", "[v]",
           *(["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] if sound else []),
           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", args.out)
    print(f"{args.out}: {probe(args.out)['seconds']:.2f} s, was {clip['seconds']:.2f} s")


def reveal(args):
    before, after = probe(args.before), probe(args.after)
    is_new(args.out)
    if (before["w"], before["h"]) != (after["w"], after["h"]):
        sys.exit(f"The pictures have different sizes: {before['w']}x{before['h']} and {after['w']}x{after['h']}.")
    shape = before["w"] / before["h"]
    near = [(a, b) for a, b in ((1080, 1920), (1920, 1080), (1080, 1350), (1080, 1080)) if abs(shape * b / a - 1) < 0.03]
    k = 1080 / min(before["w"], before["h"])
    w, h = near[0] if near else (int(round(n * k / 2)) * 2 for n in (before["w"], before["h"]))
    total = args.rest + args.seconds + args.hold
    upright = args.start_at in ("top", "bottom")
    size, across = (h, w) if upright else (w, h)
    glow = int(size * 0.16 / 2) * 2
    # 0 to 1, slow at both ends
    go = f"(st(0,clip((t-{args.rest})/{args.seconds},0,1))*0+ld(0)*ld(0)*(3-2*ld(0)))"
    far = args.start_at in ("bottom", "right")
    edge = f"({size}-{size}*{go})" if far else f"({size}*{go})"
    mask, light = (edge if far else f"({edge}-{size})"), f"({edge}-{glow // 2})"
    move = (lambda e: f"x=0:y='{e}'") if upright else (lambda e: f"x='{e}':y=0")
    strip, axis = (f"{across}x{glow}", "Y") if upright else (f"{glow}x{across}", "X")
    line = f"255*(exp(-pow(({axis}-{glow / 2})/{size * 0.0016},2))+0.55*exp(-pow(({axis}-{glow / 2})/{size * 0.022},2)))"
    r = args.fps
    steps = [
        f"[0:v]{fit(before, w, h)},setsar=1,format=gbrp[a]", f"[1:v]{fit(after, w, h)},setsar=1,format=gbrp[b]",
        f"color=black:s={w}x{h}:r={r}:d={total}[dark]", f"color=white:s={w}x{h}:r={r}:d={total}[white]",
        f"[dark][white]overlay={move(mask)}:eval=frame,format=gray[m]",
        "[b][m]alphamerge[open]", "[a][open]overlay=format=gbrp[both]",
        f"color=white:s={strip}:r=1:d=1,format=rgba,geq=r=255:g=238:b=205:a='min(255,{line})',"
        f"loop=loop=-1:size=1,setpts=N/{r}/TB,fps={r},trim=0:{total},"
        f"fade=t=in:st={max(0, args.rest - 0.4)}:d=0.4:alpha=1,"
        f"fade=t=out:st={args.rest + args.seconds - 0.1}:d=0.5:alpha=1[light]",
        f"[both][light]overlay={move(light)}:eval=frame:format=gbrp,format=yuv420p[v]"]
    picture = ["-loop", "1", "-framerate", str(r), "-t", f"{total}"]
    ffmpeg("-n", *picture, "-i", args.before, *picture, "-i", args.after, "-filter_complex", ";".join(steps),
           "-map", "[v]", "-t", f"{total}", "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", args.out)
    print(f"{args.out}: {w}x{h}, {args.rest} s still, {args.seconds} s for the line, {args.hold} s still")


def compare(args):
    left, right = probe(args.blockout), probe(args.draft)
    base = os.path.splitext(args.draft)[0] + "_compare"
    seconds = min(left["seconds"], right["seconds"])
    if abs(left["seconds"] - right["seconds"]) > 0.25:
        print(f"The lengths differ: blockout {left['seconds']:.2f} s, draft {right['seconds']:.2f} s")
    chain = "scale=-2:960:flags=lanczos,setsar=1,fps=24"
    ffmpeg("-y", "-i", left["path"], "-i", right["path"], "-filter_complex",
           f"[0:v]{chain},pad=iw+8:ih:0:0:gray[l];[1:v]{chain}[r];[l][r]hstack=shortest=1,format=yuv420p[v]",
           "-map", "[v]", *(["-map", "1:a"] if right["sound"] else []), "-t", f"{seconds:.3f}",
           "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-movflags", "+faststart", base + ".mp4")
    every = max(0.5, seconds / 20)
    count = max(1, math.ceil(seconds / every - 0.01))
    columns = min(5, count)
    ffmpeg("-y", "-i", base + ".mp4", "-vf",
           f"fps=1/{every:.4f}:round=down,scale=360:-2,tile={columns}x{math.ceil(count / columns)}:padding=6",
           "-frames:v", "1", "-q:v", "3", base + ".jpg")
    print(f"{base}.mp4: blockout left, draft right")
    print(f"{base}.jpg: one pair every {every:.2f} s, read it row by row")


def strip(args):
    clip = probe(args.clip)
    start, end = args.start, min(args.end or clip["seconds"], clip["seconds"])
    if not 0 <= start < end or args.per_second < 1:
        sys.exit(f"Nothing to show: the clip is {clip['seconds']:.2f} s long.")
    out = os.path.splitext(args.clip)[0] + "_strip.jpg"
    rows = max(1, math.ceil(end - start - 0.05))
    if rows > 20:
        sys.exit(f"That is {end - start:.0f} seconds. Show at most 20 at a time, such as: strip {args.clip} 0 20")
    wide = 200 if clip["h"] >= clip["w"] else 320
    ffmpeg("-y", "-ss", f"{start}", "-t", f"{end - start}", "-i", args.clip, "-vf",
           f"fps={args.per_second}:round=down,scale={wide}:-2,tile={args.per_second}x{rows}:padding=4", "-frames:v", "1", "-q:v", "3", out)
    print(f"{out}: one row per second from {start:g} s, {args.per_second} stills in each row")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    jobs = parser.add_subparsers(dest="job", required=True)
    j = jobs.add_parser("join", help="join scenes into one film")
    j.add_argument("clips", nargs="+")
    j.add_argument("-o", "--out", required=True)
    j.add_argument("--size", help="such as 1080x1920. Default: the size of the largest clip")
    j.add_argument("--fps", type=int, default=24)
    j.set_defaults(go=join)
    x = jobs.add_parser("cut", help="take a part out of a clip")
    x.add_argument("clip")
    x.add_argument("start", type=float, help="second where the bad part starts")
    x.add_argument("end", type=float, help="second where it ends")
    x.add_argument("-o", "--out", required=True)
    x.set_defaults(go=cut)
    v = jobs.add_parser("reveal", help="a line of light uncovers the second picture")
    v.add_argument("before")
    v.add_argument("after")
    v.add_argument("-o", "--out", required=True)
    v.add_argument("--seconds", type=float, default=8, help="how long the line travels")
    v.add_argument("--rest", type=float, default=0.8, help="seconds still at the start")
    v.add_argument("--hold", type=float, default=2, help="seconds still at the end")
    v.add_argument("--start-at", choices=("top", "bottom", "left", "right"), default="top")
    v.add_argument("--fps", type=int, default=24)
    v.set_defaults(go=reveal)
    s = jobs.add_parser("strip", help="many stills of one clip, one row per second")
    s.add_argument("clip")
    s.add_argument("start", type=float, nargs="?", default=0)
    s.add_argument("end", type=float, nargs="?")
    s.add_argument("--per-second", type=int, default=6)
    s.set_defaults(go=strip)
    c = jobs.add_parser("compare", help="blockout and draft side by side")
    c.add_argument("blockout")
    c.add_argument("draft")
    c.set_defaults(go=compare)
    args = parser.parse_args()
    args.go(args)


if __name__ == "__main__":
    main()
