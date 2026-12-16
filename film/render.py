"""Render the silent judge cut with original typography and animated data graphics.
Run from the kit root with Pillow and FFmpeg on macOS. No network or model calls.
"""

import json, math, subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from first import append

stats = {"m": {}, "a": {}, "rows": {}}
append(stats)
m = {**stats["m"], **json.loads(Path("results/metrics.json").read_text())}
proofs = json.loads(Path("reference/loader-proof.json").read_text())[0]["response"][
    "conditional_result"
]
assert proofs["verdict"] == "INSUFFICIENT"
assert (
    m["gold-rescue-translate"]["exact"] == 204
    and m["gold-rescue-translate"]["proof"] == 60
)
assert (
    m["sample-incumbent-audit"]["proof"] == 18
    and m["blind-incumbent-short"]["perfect"] == 30
)
assert m["gold-rescue-audit"]["correct"] == 187
W, H = 1920, 1080
FPS = 20
ink = "#102e2a"
paper = "#f7f6ef"
green = "#086450"
light = "#a3e7bc"
muted = "#536a63"
red = "#9c3826"
white = "#ffffff"
s = "Arial"
b = "Arial Bold"
ser = "Georgia"
bold = "Georgia Bold"
mono = "Courier New Bold"


@lru_cache(None)
def font(face, size):
    return ImageFont.truetype(
        "/System/Library/Fonts/Supplemental/" + face + ".ttf", size
    )


def tx(x, y, msg, sz=38, face=s, col=None, anchor="lm", cap=None):
    f = font(face, sz)
    if cap and dr.textlength(msg, font=f) > cap:
        f = font(face, int(sz * cap / dr.textlength(msg, font=f)))
    rect = dr.textbbox((x, y), msg, font=f, anchor=anchor)
    assert rect[0] >= 0 and rect[2] < W and rect[1] >= 0 and rect[3] < H, (rect, msg)
    dr.text((x, y), msg, font=f, fill=col or fg, anchor=anchor)


def box(x, y, w, h, c, r=25):
    dr.rounded_rectangle((x, y, x + w, y + h), radius=r, fill=c)


def step(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def start(i, t, label, title, dark=False):
    global frame, dr, fg, bg, sub, tint
    fg, bg, sub, tint = (
        (paper, ink, "#c0d4c9", light) if dark else (ink, paper, muted, green)
    )
    frame = Image.new("RGB", (W, H), bg)
    dr = ImageDraw.Draw(frame)
    dr.ellipse((160, 68, 220, 128), fill=light if dark else "#72b499")
    dr.ellipse((120, 68, 180, 128), fill=bg, outline=fg, width=4)
    tx(245, 95, "Two Worlds", 47, bold)
    tx(1800, 95, str(i + 1).zfill(2) + "   /   " + label.upper(), 29, mono, tint, "rm")
    box(120, 168, 1680, 3, sub, 0)
    tx(120, 282 + int(19 * (1 - step(t / 0.45))), title, 83, ser, cap=1680)


def bottom(text, source):
    tx(120, 900, text, 43, b, cap=1680)
    tx(120, 987, source, 29, s, sub, cap=1680)


def pair(x, y, a, b, caption, subnote, clock):
    box(x, y, 795, 416, white)
    tx(x + 45, y + 68, caption, 29, mono, green)
    tx(x + 45, y + 192, a, 74, ser, ink)
    tx(x + 365, y + 192, "→", 60, "Arial", muted, "mm")
    if clock > 0:
        tx(
            x + 460 + int(36 * (1 - step(clock / 0.6))),
            y + 192,
            b,
            74,
            ser,
            ink,
            cap=292,
        )
    tx(x + 45, y + 338, subnote, 33, s, muted, cap=704)


def world(x, w, ok, t):
    a, bn, l, r = w
    colour = green if ok else red
    box(x, 442, 810, 388, white)
    tx(
        x + 42,
        496,
        ("A   /   MORE RETURN" if ok else "B   /   FEWER RETURN"),
        31,
        mono,
        colour,
    )
    for i, (k, n, q) in enumerate([(l, a, 20), (r, bn, 30)]):
        v = step((t - 0.4 * i) / 0.7)
        y = 615 + i * 122
        tx(x + 42, y, str(q) + "% of " + str(n), 37, s, ink)
        box(x + 310, y - 19, 271, 38, "#edf0ed", 9)
        box(x + 310, y - 19, max(2, 271 * v * k / max(l, r)), 38, colour, 9)
        tx(x + 755, y, str(k), 56, ser, ink, "rm")


def bars(names, vals, total, t, subtitle):
    tx(120, 394, subtitle, 30, mono, tint, cap=1680)
    for i, (name, val) in enumerate(zip(names, vals, strict=True)):
        y = 510 + i * 121
        tx(120, y, name, 40, b if i == 2 else s)
        box(670, y - 24, 775, 48, "#30504a" if bg == ink else "#dee6dc", 10)
        w = step((t - 0.22 * i - 0.25) / 1.25) * val / total
        if w > 0:
            box(670, y - 24, max(4, 775 * w), 48, tint if i == 2 else sub, 10)
        tx(1795, y, f"{val} / {total}", 50, b if i == 2 else s, fg, "rm")


def render(i, t, at, total):
    if i == 0:
        start(i, t, "The headline", "Fewer households own their homes?", True)
        tx(
            120,
            405,
            "ENGLAND AND WALES    /    CENSUS    /    2011 TO 2021",
            30,
            mono,
            light,
        )
        tx(120, 560, "64.3%", 156, ser)
        tx(715, 560, "→", 110, s, light, "mm")
        tx(970, 560, "62.5%", 156, ser)
        tx(120, 756, "The ownership share fell. Did the count fall too?", 53, ser)
        bottom(
            "An editor needs one more fact.",
            "Source   /   Office for National Statistics, Housing, England and Wales, Census 2021, Tenure",
        )
    elif i == 1:
        start(i, t, "The reveal", "The count went up.")
        pair(
            120,
            376,
            "64.3%",
            "62.5%",
            "SHARE OF HOUSEHOLDS",
            "Down 1.8 percentage points",
            t - 0.3,
        )
        pair(
            1005,
            376,
            "15.0m",
            "15.5m",
            "OWNER-OCCUPIED HOUSEHOLDS",
            "Up about half a million households",
            t - 0.75,
        )
        bottom(
            "A share and a count can move in opposite directions.",
            "Reported figures   /   Office for National Statistics, Census 2021. Counts shown in millions.",
        )
    elif i == 2:
        start(i, t, "A library example", "“More readers returned.”")
        tx(
            120,
            404,
            "THE SAME RATES    /    TWO POSSIBLE SETS OF TOTALS",
            30,
            mono,
            green,
        )
        world(120, proofs["worlds"][0], True, t - 0.5)
        world(990, proofs["worlds"][1], False, t - 1.3)
        bottom(
            "Ask for both readership totals before printing the headline.",
            "Illustration   /   Exact shares of 20% and 30%. Both examples preserve every reported percentage.",
        )
    elif i == 3:
        start(i, t, "Training on Adaption", "Teach the model when to ask.", True)
        for j, (num, top, desc) in enumerate(
            [
                ("2,100", "Training examples", "Write a verdict or an audit."),
                ("55", "Decisions changed", "1,676 comparable rewrites."),
                ("35", "Uncertainty lost", "Rewritten as contradictions."),
            ]
        ):
            x = 120 + j * 566
            y = 395 + int(30 * (1 - step((t - j * 0.25) / 0.65)))
            box(x, y, 534, 378, "#1b423a")
            tx(x + 35, y + 98, num, 94, ser, light)
            tx(x + 35, y + 218, top, 39, b, cap=463)
            tx(x + 35, y + 298, desc, 31, s, sub, cap=463)
        bottom(
            "We kept the original answers and trained Qwen3.5-4B on Adaption.",
            "Adaptive Data and Visualize   /   424 rewrites lacked a comparable decision. AutoScientist trained the first adapter.",
        )
    elif i == 4:
        start(i, t, "Blind test", "Can it get all three right?")
        bars(
            ["Base model", "Base + 3 examples", "Adaption adapter"],
            [
                m["blind-" + k + "-short"]["perfect"]
                for k in ("plain", "three", "incumbent")
            ],
            100,
            t,
            "COMPLETE GROUPS    /    ONE SUPPORTED, ONE CONTRADICTED, ONE UNRESOLVED",
        )
        bottom(
            "The adapter got 213 of 300 individual verdicts right.",
            "Blind label test   /   100 synthetic groups. Same backbone, same prompts. The three-example baseline got 173 of 300 right.",
        )
    elif i == 5:
        start(i, t, "Inspect the proof", "A right verdict can hide bad math.")
        tx(
            120,
            408,
            "ADAPTION    /    90 DETAILED AUDITS DRAWN FROM THE BLIND TEST",
            30,
            mono,
            tint,
        )
        for j, (v, title, note) in enumerate(
            [
                (
                    "85 / 90",
                    "Correct verdicts",
                    "The output also had to be valid JSON.",
                ),
                (
                    "18 / 30",
                    "Valid opposing examples",
                    "Both examples had to fit every figure.",
                ),
            ]
        ):
            x = 120 + 850 * j
            box(x, 458, 817, 335, white)
            tx(x + 40, 545, v, 78, ser, green if not j else red)
            tx(x + 40, 661, title, 41, b)
            tx(x + 40, 736, note, 33, s, sub, cap=740)
        bottom(
            "So we split the task. The model reads the text. Code checks the math.",
            "A valid proof needs one example where the headline holds and another where it fails, in that order.",
        )
    elif i == 6:
        start(i, t, "Separate Colab adapter", "What did the model actually read?", True)
        tx(
            120,
            405,
            "2,520 EXAMPLES    /    NEW LORA ADAPTER    /    NVIDIA L4",
            30,
            mono,
            light,
        )
        for j, (k, v) in enumerate(
            [
                ("Quantity", "Returning readers"),
                ("Shares", "20% and 30%"),
                ("Totals", "Both unknown"),
                ("Claim", "Later count > earlier count"),
            ]
        ):
            y = 494 + j * 86
            tx(120, y, k, 42, s, sub)
            if t > 0.2 * j:
                tx(645, y, v, 47, b)
        bottom(
            "The checker builds the two worlds from these facts alone.",
            "Recorded library example   /   Separate training on Colab after the second Adaption job failed evaluation.",
        )
    elif i == 7:
        start(i, t, "Fresh benchmark", "The same checker for every model.")
        bars(
            ["Base model", "Base + 3 examples", "Colab adapter"],
            [
                m["gold-" + k + "-translate"]["perfect"]
                for k in ("plain", "three", "rescue")
            ],
            60,
            t,
            "COMPLETE GROUPS    /    NEW SYNTHETIC CLAIMS    /    FOUR CLAIM TYPES",
        )
        bottom(
            "All 204 translations matched. All 60 two-world proofs passed.",
            "Includes 24 zero-rate controls outside the triples. Without the checker the Colab adapter got 187 of 204 audit verdicts right.",
        )
    elif i == 8:
        case = json.loads(Path("reference/tw2-Live.json").read_text())["outputs"][5]
        assert json.loads(case["raw_adaption"])["verdict"] == "SUPPORTED"
        assert (
            case["result"]["decision"]["verdict"] == "CONTRADICTED"
            and case["result"]["review"]
        )
        start(i, t, "Recorded disagreement", "Back to the census. Would this pass?")
        tx(
            120,
            410,
            "“The share fell by 1.8% relative to the 2011 share.”",
            58,
            ser,
            ink,
        )
        for j, (lab, decision, why, color) in enumerate(
            [
                (
                    "ADAPTION AUDIT",
                    "Supported",
                    "It calculated 2.8% but approved 1.8%.",
                    red,
                ),
                (
                    "SECOND READING + CHECKER",
                    "Contradicted",
                    "(62.5 − 64.3) ÷ 64.3 × 100 ≈ −2.80%",
                    green,
                ),
            ]
        ):
            x = 120 + j * 852
            if t > j * 1.6:
                box(x, 500, 810, 300, white)
                tx(x + 40, 560, lab, 30, mono, color)
                tx(x + 40, 653, decision, 58, ser, ink)
                tx(x + 40, 746, why, 35, s, muted, cap=722)
        bottom(
            "Hold for review. A percentage point and a percent are different units.",
            "Recorded on a Tesla T4 using both saved adapters. Constructed headline using published ONS figures. Outside the benchmark.",
        )
    else:
        start(i, t, "The editor’s decision", "Print what the evidence supports.", True)
        tx(120, 410, "SUGGESTED WORDING    /    THE CENSUS", 30, mono, light)
        tx(120, 548, "“The ownership share fell by", 86, ser)
        tx(120, 662, "1.8 percentage points.”", 86, ser)
        bottom(
            "Open Two Worlds, change a total and inspect the proof.",
            "The live calculator runs offline. The model tabs replay logged predictions. Always check the source and rounding.",
        )
    box(0, 1068, max(2, W * at / total), 12, tint, 0)
    return frame


if __name__ == "__main__":
    durations = [7, 7, 10, 9, 8, 9, 8, 9, 11, 7]
    total = sum(durations) * FPS
    folder = Path("film")
    frames = 0
    with subprocess.Popen(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(folder / "Two Worlds.mp4"),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for i, d in enumerate(durations):
            for j in range(d * FPS):
                image = render(i, j / FPS, frames, total)
                if j == 3 * FPS:
                    image.resize((640, 360)).save(folder / f"check{i}.png")
                proc.stdin.write(image.tobytes())
                frames += 1
        proc.stdin.close()
        assert proc.wait() == 0
    print(frames, total)
