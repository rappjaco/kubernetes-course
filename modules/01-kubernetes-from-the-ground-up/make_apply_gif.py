"""Draw the animated 'kubectl apply, end to end' diagram used in build.py.

Run after changing the steps:  python make_apply_gif.py
Needs Pillow (installed with python-pptx) and the DejaVu fonts.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "assets" / "apply-end-to-end.gif"
W, H = 1600, 636

INK, INK2 = "#0F172A", "#1E293B"
MUTED, FAINT, LINE, SOFT = "#64748B", "#94A3B8", "#E2E8F0", "#F8FAFC"
ACCENT, ACCENT_LT, TEAL, WHITE = "#326CE5", "#E8EFFF", "#0D9488", "#FFFFFF"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)


# name: box (x0, y0, x1, y1)
BOXES = {
    "kubectl": (10, 40, 190, 130),
    "etcd": (220, 40, 400, 130),
    "controllers": (430, 40, 610, 130),
    "scheduler": (640, 40, 820, 130),
    "API server": (10, 270, 820, 370),
    "kubelet": (200, 500, 380, 590),
    "containerd": (510, 500, 680, 590),
    "runc": (728, 500, 820, 590),
}

# second line inside a box
SUBTITLES = {"containerd": "runtime", "runc": "starts it"}

# containerd hands off to runc, drawn as part of step 7
HANDOFF = ((680, 545), (728, 545))

# arrow per step: (start, end), drawn between the boxes involved
FLOWS = [
    ((100, 130), (100, 270)),   # 1 kubectl -> API
    ((310, 270), (310, 130)),   # 2 API -> etcd
    ((520, 130), (520, 270)),   # 3 controller -> API
    ((520, 130), (520, 270)),   # 4 controller -> API
    ((730, 130), (730, 270)),   # 5 scheduler -> API
    ((265, 370), (265, 500)),   # 6 API -> kubelet
    ((380, 545), (510, 545)),   # 7 kubelet -> containerd
    ((355, 500), (355, 370)),   # 8 kubelet -> API
]
ACTIVE = [
    ("kubectl", "API server"), ("API server", "etcd"),
    ("controllers", "API server"), ("controllers", "API server"),
    ("scheduler", "API server"), ("API server", "kubelet"),
    ("kubelet", "containerd", "runc"), ("kubelet", "API server"),
]
LABELS = ["POST / PATCH", "persist", "create ReplicaSet", "create 3 Pods",
          "set nodeName", "Pod assigned", "CRI calls", "status"]
STEPS = [
    "kubectl sends the manifest to the API server as a POST or PATCH.",
    "The server authenticates, authorizes, admits, validates, and persists "
    "the object to etcd.",
    "The deployment controller notices a new Deployment and creates a "
    "ReplicaSet for it.",
    "The ReplicaSet controller sees 0 of 3 and creates three Pods with no "
    "node assigned.",
    "The scheduler filters and scores nodes, then binds each Pod by writing "
    "nodeName.",
    "The kubelet on each chosen node sees a Pod assigned to it.",
    "The kubelet asks containerd, through CRI, to pull the image and start "
    "the containers. runc creates them.",
    "Status flows back up: Pod \u2192 ReplicaSet \u2192 Deployment, and "
    "Service endpoints update.",
]


def wrap(draw, text, fnt, width):
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


def arrow(draw, start, end, t, color):
    (x0, y0), (x1, y1) = start, end
    x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    draw.line((x0, y0, x, y), fill=color, width=7)
    dx = (x1 > x0) - (x1 < x0)
    dy = (y1 > y0) - (y1 < y0)
    draw.polygon([(x + dx * 4, y + dy * 4),
                  (x - dx * 18 - dy * 13, y - dy * 18 - dx * 13),
                  (x - dx * 18 + dy * 13, y - dy * 18 + dx * 13)], fill=color)


def frame(step=None, t=1.0):
    """One frame. step=None is the overview, which also serves as the still."""
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    active = ACTIVE[step] if step is not None else ()
    color = TEAL if step is not None and step >= 4 else ACCENT

    for name, box in BOXES.items():
        on = name in active
        hub = name == "API server"
        d.rounded_rectangle(box, radius=14,
                            fill=color if on else (INK2 if hub else SOFT),
                            outline=color if on else LINE, width=3)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        sublabel = SUBTITLES.get(name)
        d.text((cx, cy - 13 if sublabel else cy), name, font=font(24, True),
               anchor="mm", fill=WHITE if on or hub else INK)
        if sublabel:
            d.text((cx, cy + 19), sublabel, font=font(17), anchor="mm",
                   fill=WHITE if on else MUTED)

    if step is None:
        for i, (start, end) in enumerate(FLOWS):
            if i != 3:
                arrow(d, start, end, 1.0, FAINT)
        arrow(d, *HANDOFF, 1.0, FAINT)
    else:
        start, end = FLOWS[step]
        arrow(d, start, end, t, color)
        if "runc" in active and t == 1.0:
            arrow(d, *HANDOFF, 1.0, color)
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        label, fnt = f"{step + 1}. {LABELS[step]}", font(20, True)
        half = d.textlength(label, font=fnt) / 2 + 10
        if start[1] == end[1]:          # horizontal arrow: label above it
            my -= 62
        cx = min(max(mx, half + 4), 830 - half)
        d.rounded_rectangle((cx - half, my - 17, cx + half, my + 17),
                            radius=8, fill=WHITE, outline=color, width=2)
        d.text((cx, my), label, font=fnt, anchor="mm", fill=INK)

    body = font(20)
    for i, text in enumerate(STEPS):
        y = 6 + i * 79
        on = i == step
        badge = (TEAL if i >= 4 else ACCENT)
        if step is not None and not on:
            badge = FAINT
        if on:
            d.rounded_rectangle((856, y - 4, W - 2, y + 70), radius=10,
                                fill=ACCENT_LT)
        d.ellipse((866, y + 10, 908, y + 52), fill=badge)
        d.text((887, y + 31), str(i + 1), font=font(20, True), anchor="mm",
               fill=WHITE)
        lines = wrap(d, text, body, W - 930 - 12)
        top = y + 33 - len(lines) * 13
        for n, line in enumerate(lines):
            d.text((926, top + n * 26), line, font=body,
                   fill=INK if on or step is None else MUTED)
    return img


def main():
    frames, times = [frame()], [3000]
    for step in range(len(STEPS)):
        for t, ms in ((0.35, 180), (0.7, 180), (1.0, 2800)):
            frames.append(frame(step, t))
            times.append(ms)
    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(OUT, save_all=True, append_images=frames[1:],
                   duration=times, loop=0, optimize=True)
    print(f"wrote {OUT} ({len(frames)} frames, {OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
