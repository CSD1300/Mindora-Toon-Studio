"""Frame-by-frame 2D stickman renderer for MINDORA BEYOND.

This renderer is intentionally independent of the inherited 3D ToonKit stage.
It draws every frame from vector primitives with time-based character motion.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from PIL import Image, ImageDraw, ImageFont

try:
    import imageio_ffmpeg
except ImportError:  # pragma: no cover - reported by dependency check
    imageio_ffmpeg = None


DEFAULT_FPS = 24
ACCENT = (255, 218, 74)
INK = (28, 32, 44)


@dataclass
class SceneSpan:
    scene: dict[str, Any]
    start: float
    end: float

    @property
    def duration(self) -> float:
        return max(0.001, self.end - self.start)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * _clamp(t, 0.0, 1.0)


def _ease(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def split_caption(text: str, words_per_chunk: int = 4) -> list[list[str]]:
    """Split caption text into compact, single-line chunks (3–4 words where possible)."""
    words = re.findall(r"\S+", str(text or "").strip())
    if not words:
        return []
    size = max(3, min(4, int(words_per_chunk)))
    chunks: list[list[str]] = []
    i = 0
    while i < len(words):
        remaining = len(words) - i
        take = size
        if remaining > size and remaining - size < 3:
            take = max(3, remaining - 3)
        chunks.append(words[i:i + take])
        i += take
    return chunks


def _font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    candidates = []
    if os.name == "nt":
        candidates += [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
                       r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    candidates += ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", "Arial.ttf"]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _line(draw: ImageDraw.ImageDraw, points: list[tuple[float, float]], fill=INK, width=5) -> None:
    draw.line(points, fill=fill, width=max(1, int(width)), joint="curve")


def _segment(origin: tuple[float, float], length: float, angle: float) -> tuple[float, float]:
    return origin[0] + math.sin(angle) * length, origin[1] + math.cos(angle) * length


def _draw_background(image: Image.Image, kind: str, t: float) -> None:
    w, h = image.size
    draw = ImageDraw.Draw(image)
    palettes = {
        "home": ((255, 223, 191), (255, 244, 222), (218, 177, 126)),
        "office": ((190, 224, 255), (235, 246, 255), (171, 197, 219)),
        "park": ((158, 220, 171), (222, 244, 197), (110, 170, 115)),
        "night": ((40, 48, 94), (91, 99, 151), (42, 46, 76)),
        "abstract": ((190, 181, 255), (255, 218, 238), (143, 132, 203)),
        "classroom": ((255, 229, 156), (255, 247, 215), (194, 169, 111)),
        "street": ((184, 218, 238), (245, 241, 220), (140, 153, 166)),
    }
    top, bottom, floor = palettes.get(kind, palettes["abstract"])
    for y in range(h):
        p = y / max(1, h - 1)
        col = tuple(int(_lerp(top[i], bottom[i], p)) for i in range(3))
        draw.line((0, y, w, y), fill=col)
    horizon = int(h * 0.76)
    draw.rectangle((0, horizon, w, h), fill=floor)
    draw.line((0, horizon, w, horizon), fill=tuple(max(0, c - 25) for c in floor), width=max(2, h // 240))

    # Moving clouds / ambient shapes keep the environment alive between actions.
    cloud_y = int(h * 0.18)
    for i in range(3):
        x = int(((i * 0.37 + t * 0.018) % 1.35 - 0.15) * w)
        y = cloud_y + int(math.sin(t * 0.7 + i) * h * 0.012)
        if kind != "night":
            cloud = (255, 255, 255, 145)
            layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            r = max(12, int(h * 0.035))
            ld.ellipse((x, y, x + 2*r, y + r), fill=cloud)
            ld.ellipse((x + r//2, y-r//2, x + 2*r, y + r), fill=cloud)
            ld.ellipse((x + r, y, x + 3*r, y + r), fill=cloud)
            image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    if kind == "night":
        for i in range(24):
            x = (i * 83) % w
            y = (i * 47) % max(1, int(h * 0.56))
            draw.ellipse((x, y, x + 3, y + 3), fill=(255, 246, 185))
        draw.ellipse((int(w*.79), int(h*.10), int(w*.89), int(h*.20)), fill=(255, 239, 183))
    else:
        draw.ellipse((int(w*.79), int(h*.08), int(w*.89), int(h*.18)), fill=(255, 220, 115))

    if kind == "home":
        draw.rectangle((int(w*.08), int(h*.28), int(w*.32), horizon), fill=(255, 244, 221), outline=INK, width=3)
        draw.rectangle((int(w*.12), int(h*.36), int(w*.27), int(h*.57)), fill=(168, 219, 246), outline=INK, width=3)
        draw.line((int(w*.195), int(h*.36), int(w*.195), int(h*.57)), fill=INK, width=3)
        draw.line((int(w*.12), int(h*.465), int(w*.27), int(h*.465)), fill=INK, width=3)
        draw.rectangle((int(w*.67), int(h*.45), int(w*.86), horizon), fill=(180, 119, 82), outline=INK, width=3)
    elif kind == "office":
        for i in range(4):
            x = int(w * (0.07 + i * 0.22))
            draw.rectangle((x, int(h*.30), x+int(w*.13), int(h*.58)), fill=(245, 250, 255), outline=INK, width=3)
            draw.line((x, int(h*.44), x+int(w*.13), int(h*.44)), fill=(142, 174, 204), width=2)
        draw.rectangle((int(w*.10), int(h*.62), int(w*.90), int(h*.68)), fill=(119, 91, 75), outline=INK, width=3)
    elif kind == "park":
        for x in (0.12, 0.88):
            cx = int(w*x); cy = int(h*.59)
            draw.rectangle((cx-int(w*.012), cy, cx+int(w*.012), horizon), fill=(111, 79, 54))
            draw.ellipse((cx-int(w*.09), cy-int(h*.22), cx+int(w*.09), cy+int(h*.02)), fill=(81, 165, 103), outline=INK, width=3)
    elif kind == "classroom":
        draw.rectangle((int(w*.08), int(h*.22), int(w*.92), int(h*.53)), fill=(70, 125, 107), outline=INK, width=4)
        # Chalk-like abstract marks only; no readable text.
        draw.line((int(w*.18), int(h*.35), int(w*.35), int(h*.35)), fill=(232, 239, 215), width=5)
        draw.ellipse((int(w*.58), int(h*.30), int(w*.66), int(h*.42)), outline=(232, 239, 215), width=4)
    elif kind == "street":
        for i, x in enumerate((0.03, 0.78)):
            bx = int(w*x)
            draw.rectangle((bx, int(h*(.35 + .06*i)), bx+int(w*.16), horizon), fill=(189, 183, 192), outline=INK, width=3)
            for wy in range(int(h*.42), horizon, int(h*.09)):
                draw.rectangle((bx+int(w*.03), wy, bx+int(w*.06), wy+int(h*.045)), fill=(255, 227, 150))
                draw.rectangle((bx+int(w*.10), wy, bx+int(w*.13), wy+int(h*.045)), fill=(255, 227, 150))


def _draw_actor(image: Image.Image, actor: dict[str, Any], t: float, scene_duration: float, index: int = 0) -> None:
    draw = ImageDraw.Draw(image)
    w, h = image.size
    scale = _clamp(float(actor.get("scale", 1.0)), 0.45, 1.8)
    x = _clamp(float(actor.get("x", 0.5)), -0.1, 1.1) * w
    ground = _clamp(float(actor.get("y", 0.77)), 0.45, 0.98) * h
    action = str(actor.get("action", "idle")).lower().replace("-", "_")
    expression = str(actor.get("expression", "neutral")).lower()
    beats = actor.get("beats", [])
    if isinstance(beats, list):
        valid = sorted((b for b in beats if isinstance(b, dict) and float(b.get("at", 0)) <= t), key=lambda b: float(b.get("at", 0)))
        if valid:
            action = str(valid[-1].get("action", action)).lower().replace("-", "_")
            expression = str(valid[-1].get("expression", expression)).lower()
    if action not in {"idle", "walk", "run", "talk", "think", "point", "angry", "sad", "celebrate", "comfort", "cross_arms", "shrug", "wave", "sit", "listen", "withdraw"}:
        action = "idle"

    phase = t * (9.0 if action == "run" else 5.4) + index * 1.7
    swing = math.sin(phase)
    bob = abs(math.sin(phase)) * h * (0.008 if action in ("walk", "run") else 0.003)
    progress = _clamp(t / max(0.1, scene_duration), 0.0, 1.0)
    if action in ("walk", "run"):
        direction = -1.0 if str(actor.get("direction", "right")).lower() == "left" else 1.0
        if "x_start" in actor or "x_end" in actor:
            x0 = float(actor.get("x_start", actor.get("x", 0.5))) * w
            x1 = float(actor.get("x_end", actor.get("x", 0.5))) * w
            x = _lerp(x0, x1, _ease(progress))
        else:
            distance = float(actor.get("travel", 0.12 if action == "walk" else 0.20))
            x += (progress - 0.5) * distance * w * direction
    ground -= bob

    unit = h * 0.22 * scale
    head_r = h * 0.073 * scale
    head_c = (x, ground - unit*2.02)
    neck = (x, ground - unit*1.63)
    hip = (x, ground - unit*0.38)
    shoulder_y = neck[1] + unit*0.12
    shoulder_l = (x - unit*0.20, shoulder_y)
    shoulder_r = (x + unit*0.20, shoulder_y)
    line_w = max(3, int(h * 0.006 * scale))
    limb = unit * 0.88

    # Pose angles are radians from vertical-down. Arms are intentionally thin stick limbs.
    if action in ("walk", "run"):
        amp = 0.75 if action == "run" else 0.48
        arm_l, arm_r = -0.25 + swing*amp, 0.25 - swing*amp
        leg_l, leg_r = -0.22 - swing*amp, 0.22 + swing*amp
    elif action == "think":
        arm_l, arm_r = -0.18, 2.15
        leg_l, leg_r = -0.12, 0.12
    elif action in ("celebrate", "wave"):
        arm_l, arm_r = -2.25, 2.25
        leg_l, leg_r = -0.14, 0.14
    elif action == "point":
        arm_l, arm_r = -0.15, 1.75
        leg_l, leg_r = -0.12, 0.12
    elif action == "talk":
        arm_l, arm_r = -0.30, 1.05 + math.sin(phase*0.7)*0.30
        leg_l, leg_r = -0.10, 0.10
    elif action in ("sad", "withdraw"):
        arm_l, arm_r = -0.48, 0.48
        leg_l, leg_r = -0.08, 0.08
    elif action == "comfort":
        arm_l, arm_r = -1.05, 1.10
        leg_l, leg_r = -0.10, 0.10
    elif action == "cross_arms":
        arm_l, arm_r = -1.25, 1.25
        leg_l, leg_r = -0.10, 0.10
    elif action == "shrug":
        arm_l, arm_r = -1.55, 1.55
        leg_l, leg_r = -0.10, 0.10
    elif action == "angry":
        arm_l, arm_r = -1.20, 1.20
        leg_l, leg_r = -0.12, 0.12
    elif action == "sit":
        arm_l, arm_r = -0.20, 0.25
        leg_l, leg_r = -1.05, 0.92
    else:
        arm_l, arm_r = -0.35 + swing*.08, 0.35 - swing*.08
        leg_l, leg_r = -0.10, 0.10

    if action == "sad":
        head_c = (head_c[0] + unit*.06, head_c[1] + unit*.08)
    if action == "sit":
        hip = (x, ground - unit*0.88)
        neck = (x, ground - unit*1.78)
        shoulder_y = neck[1] + unit*.12
        shoulder_l = (x-unit*.20, shoulder_y); shoulder_r = (x+unit*.20, shoulder_y)
    torso_box = (x-unit*.20, neck[1], x+unit*.20, hip[1]+unit*.07)
    draw.ellipse(torso_box, fill=(255,255,255), outline=INK, width=line_w)
    _line(draw, [hip, _segment(hip, limb*.55, leg_l), _segment(_segment(hip, limb*.55, leg_l), limb*.55, -leg_l*.55)], width=line_w)
    _line(draw, [hip, _segment(hip, limb*.55, leg_r), _segment(_segment(hip, limb*.55, leg_r), limb*.55, -leg_r*.55)], width=line_w)

    if action == "cross_arms":
        elbow_l=(x+unit*.05, shoulder_y+unit*.38); hand_l=(x+unit*.24, shoulder_y+unit*.27)
        elbow_r=(x-unit*.05, shoulder_y+unit*.38); hand_r=(x-unit*.24, shoulder_y+unit*.27)
    elif action == "think":
        elbow_l=_segment(shoulder_l, limb*.58, arm_l); hand_l=_segment(elbow_l, limb*.52, 0.25)
        elbow_r=(x+unit*.34, head_c[1]+unit*.05); hand_r=(x+unit*.25, head_c[1]-unit*.15)
    elif action in ("celebrate", "wave"):
        elbow_l=_segment(shoulder_l, limb*.56, -1.55); hand_l=_segment(elbow_l, limb*.55, -2.15)
        elbow_r=_segment(shoulder_r, limb*.56, 1.55); hand_r=_segment(elbow_r, limb*.55, 2.15)
        if action == "wave":
            hand_r = (hand_r[0] + math.sin(t*10)*unit*.07, hand_r[1])
    elif action == "point":
        elbow_l=_segment(shoulder_l, limb*.55, arm_l); hand_l=_segment(elbow_l, limb*.55, -0.2)
        elbow_r=(x+unit*.48, shoulder_y-unit*.16); hand_r=(x+unit*1.05, shoulder_y-unit*.28)
    elif action in ("shrug", "comfort"):
        elbow_l=_segment(shoulder_l, limb*.58, arm_l); hand_l=_segment(elbow_l, limb*.48, -1.15)
        elbow_r=_segment(shoulder_r, limb*.58, arm_r); hand_r=_segment(elbow_r, limb*.48, 1.15)
    elif action in ("angry",):
        elbow_l=(x-unit*.36, shoulder_y+unit*.46); hand_l=(x-unit*.25, shoulder_y+unit*.55)
        elbow_r=(x+unit*.36, shoulder_y+unit*.46); hand_r=(x+unit*.25, shoulder_y+unit*.55)
    else:
        elbow_l=_segment(shoulder_l, limb*.55, arm_l); hand_l=_segment(elbow_l, limb*.52, arm_l*.65)
        elbow_r=_segment(shoulder_r, limb*.55, arm_r); hand_r=_segment(elbow_r, limb*.52, arm_r*.65)
    _line(draw, [shoulder_l, elbow_l, hand_l], width=line_w)
    _line(draw, [shoulder_r, elbow_r, hand_r], width=line_w)

    cx, cy = head_c
    draw.ellipse((cx-head_r, cy-head_r, cx+head_r, cy+head_r), fill=(255,255,255), outline=INK, width=line_w)
    eye_y = cy - head_r*.06
    eye_dx = head_r*.34
    eye_r = max(2, int(head_r*.085))
    blinking = (t * 0.82 + index * 0.37) % 4.6 < 0.10
    if expression == "sleepy" or blinking:
        draw.arc((cx-eye_dx-eye_r, eye_y-eye_r, cx-eye_dx+eye_r, eye_y+eye_r), 5, 175, fill=INK, width=max(2,line_w//2))
        draw.arc((cx+eye_dx-eye_r, eye_y-eye_r, cx+eye_dx+eye_r, eye_y+eye_r), 5, 175, fill=INK, width=max(2,line_w//2))
    else:
        draw.ellipse((cx-eye_dx-eye_r, eye_y-eye_r, cx-eye_dx+eye_r, eye_y+eye_r), fill=INK)
        draw.ellipse((cx+eye_dx-eye_r, eye_y-eye_r, cx+eye_dx+eye_r, eye_y+eye_r), fill=INK)
    brow_y = eye_y - head_r*.28
    if expression in ("angry", "focused"):
        draw.line((cx-eye_dx-head_r*.16, brow_y+head_r*.08, cx-eye_dx+head_r*.12, brow_y-head_r*.05), fill=INK, width=max(2,line_w//2))
        draw.line((cx+eye_dx-head_r*.12, brow_y-head_r*.05, cx+eye_dx+head_r*.16, brow_y+head_r*.08), fill=INK, width=max(2,line_w//2))
    elif expression in ("sad", "worried"):
        draw.line((cx-eye_dx-head_r*.12, brow_y-head_r*.04, cx-eye_dx+head_r*.16, brow_y+head_r*.08), fill=INK, width=max(2,line_w//2))
        draw.line((cx+eye_dx-head_r*.16, brow_y+head_r*.08, cx+eye_dx+head_r*.12, brow_y-head_r*.04), fill=INK, width=max(2,line_w//2))
    mouth_y = cy + head_r*.38
    if action == "talk" and math.sin(t*13.0 + index) > 0.05:
        draw.ellipse((cx-head_r*.12, mouth_y-head_r*.12, cx+head_r*.12, mouth_y+head_r*.22), fill=(75,48,55), outline=INK, width=max(1,line_w//3))
    elif expression in ("happy", "excited", "comforted"):
        draw.arc((cx-head_r*.25, mouth_y-head_r*.18, cx+head_r*.25, mouth_y+head_r*.20), 5, 175, fill=INK, width=max(2,line_w//2))
    elif expression in ("sad", "worried"):
        draw.arc((cx-head_r*.24, mouth_y-head_r*.02, cx+head_r*.24, mouth_y+head_r*.22), 185, 355, fill=INK, width=max(2,line_w//2))
    elif expression == "surprised":
        draw.ellipse((cx-head_r*.09, mouth_y-head_r*.06, cx+head_r*.09, mouth_y+head_r*.20), outline=INK, width=max(2,line_w//2))
    else:
        draw.line((cx-head_r*.16, mouth_y, cx+head_r*.16, mouth_y), fill=INK, width=max(2,line_w//2))


def _draw_prop(image: Image.Image, prop: dict[str, Any], t: float) -> None:
    draw = ImageDraw.Draw(image)
    w, h = image.size
    x = float(prop.get("x", .72))*w
    y = float(prop.get("y", .36))*h
    s = float(prop.get("scale", 1.0))
    bob = math.sin(t*2.3 + x*.01)*h*.012 if prop.get("motion", "float") == "float" else 0
    x += math.sin(t*1.1 + y*.01)*w*.008 if prop.get("motion") == "drift" else 0
    y += bob
    size = h*.085*s
    kind = str(prop.get("type", "thought_bubble")).lower()
    stroke = max(3, int(h*.005))
    if kind in ("thought_bubble", "speech_bubble", "stress_cloud"):
        fill = (255,255,255) if kind != "stress_cloud" else (133, 137, 160)
        draw.ellipse((x-size, y-size*.72, x+size, y+size*.72), fill=fill, outline=INK, width=stroke)
        if kind == "thought_bubble":
            draw.ellipse((x-size*.72, y+size*.64, x-size*.48, y+size*.88), fill=fill, outline=INK, width=max(2,stroke-1))
            draw.ellipse((x-size*.90, y+size*.90, x-size*.80, y+size), fill=fill, outline=INK, width=max(1,stroke-1))
        elif kind == "speech_bubble":
            draw.polygon([(x-size*.40,y+size*.55),(x-size*.65,y+size*1.02),(x+size*.05,y+size*.60)], fill=fill, outline=INK)
        else:
            for n in range(3):
                xx=x-size*.35+n*size*.35
                draw.line((xx,y-size*.15,xx+size*.15,y+size*.15),fill=(255,255,255),width=stroke)
    elif kind == "heart":
        r=size*.42
        draw.ellipse((x-r*1.5,y-r,x,y+r*.7),fill=(240,94,117),outline=INK,width=stroke)
        draw.ellipse((x-r*.05,y-r,x+r*1.5,y+r*.7),fill=(240,94,117),outline=INK,width=stroke)
        draw.polygon([(x-r*1.5,y),(x+r*1.5,y),(x,y+size*1.25)],fill=(240,94,117),outline=INK)
    elif kind == "lightbulb":
        draw.ellipse((x-size*.65,y-size*.75,x+size*.65,y+size*.55),fill=(255,232,130),outline=INK,width=stroke)
        draw.rectangle((x-size*.25,y+size*.42,x+size*.25,y+size*.72),fill=(180,190,205),outline=INK,width=stroke)
        for a in range(0,360,45):
            r1=size*.82; r2=size*1.08
            p1=(x+math.cos(math.radians(a))*r1,y+math.sin(math.radians(a))*r1)
            p2=(x+math.cos(math.radians(a))*r2,y+math.sin(math.radians(a))*r2)
            draw.line((p1,p2),fill=(255,191,63),width=stroke)
    elif kind == "phone":
        draw.rounded_rectangle((x-size*.45,y-size*.85,x+size*.45,y+size*.85),radius=int(size*.12),fill=(54,67,91),outline=INK,width=stroke)
        draw.rectangle((x-size*.34,y-size*.58,x+size*.34,y+size*.48),fill=(143,209,235))
        draw.ellipse((x-size*.05,y+size*.60,x+size*.05,y+size*.70),fill=(245,245,245))
    elif kind == "book":
        draw.polygon([(x-size,y-size*.55),(x,y-size*.35),(x,y+size*.72),(x-size,y+size*.52)],fill=(255,249,220),outline=INK)
        draw.polygon([(x,y-size*.35),(x+size,y-size*.55),(x+size,y+size*.52),(x,y+size*.72)],fill=(255,255,255),outline=INK)
        draw.line((x,y-size*.35,x,y+size*.72),fill=INK,width=stroke)
    elif kind == "star":
        pts=[]
        for i in range(10):
            r=size if i%2==0 else size*.42
            a=-math.pi/2+i*math.pi/5
            pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
        draw.polygon(pts,fill=(255,220,74),outline=INK)
    elif kind == "clock":
        draw.ellipse((x-size,y-size,x+size,y+size),fill=(255,255,255),outline=INK,width=stroke)
        draw.line((x,y,x,y-size*.55),fill=INK,width=stroke)
        draw.line((x,y,x+size*.45,y+size*.2),fill=INK,width=stroke)


class MindoraRenderer:
    def __init__(self, project: dict[str, Any], project_path: Path | None = None):
        self.project = project
        self.project_path = (project_path or Path.cwd()).resolve()
        ratio = str(project.get("aspect_ratio", "16:9"))
        default_size = (1920,1080) if ratio == "16:9" else (1080,1920)
        self.width = int(project.get("width", default_size[0]))
        self.height = int(project.get("height", default_size[1]))
        # H.264 with yuv420p requires even dimensions. Trim at most one pixel if needed.
        self.width -= self.width % 2
        self.height -= self.height % 2
        self.fps = int(project.get("fps", DEFAULT_FPS))
        self.scenes = project.get("scenes", [])
        if not isinstance(self.scenes, list) or not self.scenes:
            raise ValueError("Project must contain a non-empty 'scenes' array.")
        if self.width < 320 or self.height < 320 or self.fps < 1 or self.fps > 60:
            raise ValueError("Use width/height >= 320 and fps between 1 and 60.")
        self.voiceover = self._project_file(project.get("voiceover"))
        self.music = self._project_file(project.get("music"))
        self.music_volume = _clamp(float(project.get("music_volume", 0.16)), 0.0, 1.0)
        self.caption_enabled = bool(project.get("captions", True))
        self.output = self._project_file(project.get("output", "render/mindora-output.mp4"), allow_none=False)
        self.ffmpeg = self._ffmpeg_path()
        self.audio_duration = self._probe_duration(self.voiceover) if self.voiceover else None
        self.timeline = self._make_timeline(self.audio_duration)
        self.duration = self.timeline[-1].end
        self.frame_count = max(1, int(round(self.duration * self.fps)))

    def _project_file(self, value: Any, allow_none: bool = True) -> Path | None:
        if value in (None, ""):
            if allow_none:
                return None
            raise ValueError("Output path is required.")
        p = Path(str(value))
        return p if p.is_absolute() else (self.project_path / p).resolve()

    @staticmethod
    def _ffmpeg_path() -> str:
        if imageio_ffmpeg is None:
            raise RuntimeError("imageio-ffmpeg is missing. Run: pip install -r requirements-windows.txt")
        return imageio_ffmpeg.get_ffmpeg_exe()

    def _probe_duration(self, audio: Path) -> float:
        if not audio.exists():
            raise FileNotFoundError(f"Voiceover file not found: {audio}")
        proc = subprocess.run([self.ffmpeg, "-hide_banner", "-i", str(audio), "-f", "null", "-"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
        if not match:
            raise RuntimeError(f"Could not read audio duration from {audio}. FFmpeg output: {proc.stderr[-1200:]}")
        hh, mm, ss = match.groups()
        return int(hh)*3600 + int(mm)*60 + float(ss)

    def _make_timeline(self, audio_duration: float | None) -> list[SceneSpan]:
        spans: list[SceneSpan] = []
        cursor = 0.0
        for raw in self.scenes:
            if not isinstance(raw, dict):
                raise ValueError("Every scene must be a JSON object.")
            duration = float(raw.get("duration", 5.0))
            if duration <= 0:
                raise ValueError("Scene durations must be positive.")
            start = float(raw.get("start", cursor))
            end = float(raw.get("end", start + duration))
            if end <= start:
                raise ValueError("Scene 'end' must be greater than 'start'.")
            spans.append(SceneSpan(raw, start, end))
            cursor = end
        if spans[0].start > 0:
            spans.insert(0, SceneSpan({"background":"abstract","characters":[],"props":[],"transition":0},0.0,spans[0].start))
        if audio_duration and audio_duration > 0:
            base_end = spans[-1].end
            if base_end <= 0:
                raise ValueError("The scene timeline has no duration.")
            # Respect explicit start/end timestamps. Extend a short plan over the remaining narration;
            # proportionally compress a long untimestamped plan so every frame stays in sync.
            if abs(base_end - audio_duration) > 0.75:
                if all("start" not in s.scene and "end" not in s.scene for s in spans):
                    scale = audio_duration / base_end
                    spans = [SceneSpan(s.scene, s.start*scale, s.end*scale) for s in spans]
                elif base_end < audio_duration:
                    last = spans[-1]
                    spans[-1] = SceneSpan(last.scene, last.start, audio_duration)
                else:
                    clipped=[]
                    for s in spans:
                        if s.start >= audio_duration: break
                        clipped.append(SceneSpan(s.scene,s.start,min(s.end,audio_duration)))
                    spans = clipped
        # Normalize gaps/overlaps into a contiguous edit timeline while preserving each span length.
        normalized=[]; cursor=0.0
        for span in spans:
            d=span.duration
            normalized.append(SceneSpan(span.scene,cursor,cursor+d)); cursor += d
        if audio_duration and normalized[-1].end < audio_duration:
            last=normalized[-1]
            normalized[-1]=SceneSpan(last.scene,last.start,audio_duration)
        return normalized

    def _active_scene(self, t: float) -> SceneSpan:
        for span in self.timeline:
            if span.start <= t < span.end:
                return span
        return self.timeline[-1]

    def render_frame(self, t: float) -> Image.Image:
        span = self._active_scene(t)
        scene = span.scene
        local_t = _clamp(t-span.start, 0, span.duration)
        progress = local_t / span.duration
        image = Image.new("RGBA", (self.width,self.height), (255,255,255,255))
        _draw_background(image, str(scene.get("background", "abstract")), t)
        actors = scene.get("characters", [])
        if isinstance(actors, list):
            for i, actor in enumerate(actors):
                if isinstance(actor, dict):
                    _draw_actor(image, actor, local_t, span.duration, i)
        props = scene.get("props", [])
        if isinstance(props, list):
            for prop in props:
                if isinstance(prop, dict):
                    _draw_prop(image, prop, local_t)
        image = self._apply_camera(image, scene.get("camera", {}), progress)
        self._draw_caption(image, scene, local_t, span.duration)
        fade = float(scene.get("fade", 0.22))
        alpha = 1.0
        if fade > 0:
            alpha = min(1.0, local_t/fade, (span.duration-local_t)/fade)
            alpha = _ease(alpha)
        if alpha < 1.0:
            overlay = Image.new("RGBA", image.size, (0,0,0,int((1-alpha)*255)))
            image = Image.alpha_composite(image, overlay)
        return image.convert("RGB")

    def _apply_camera(self, image: Image.Image, camera: Any, progress: float) -> Image.Image:
        if not isinstance(camera, dict):
            return image
        z0=float(camera.get("zoom_start", camera.get("zoom", 1.0)))
        z1=float(camera.get("zoom_end", z0))
        zoom=_clamp(_lerp(z0,z1,_ease(progress)),1.0,1.35)
        if abs(zoom-1.0)<0.002 and not camera.get("pan_x") and not camera.get("pan_y"):
            return image
        w,h=image.size
        nw,nh=int(w*zoom),int(h*zoom)
        enlarged=image.resize((nw,nh),Image.Resampling.LANCZOS)
        pan_x=float(camera.get("pan_x",0.0))*w
        pan_y=float(camera.get("pan_y",0.0))*h
        left=int((nw-w)/2 + pan_x*zoom)
        top=int((nh-h)/2 + pan_y*zoom)
        left=max(0,min(nw-w,left)); top=max(0,min(nh-h,top))
        return enlarged.crop((left,top,left+w,top+h))

    def _draw_caption(self, image: Image.Image, scene: dict[str, Any], local_t: float, duration: float) -> None:
        if not self.caption_enabled:
            return
        text = str(scene.get("caption", scene.get("narration", ""))).strip()
        chunks = split_caption(text, int(scene.get("caption_words",4)))
        if not chunks:
            return
        index=min(len(chunks)-1,int((local_t/max(0.001,duration))*len(chunks)))
        words=chunks[index]
        w,h=image.size
        font_size=max(22,int(h*0.043))
        font=_font(font_size,True)
        highlight={str(x).lower().strip(".,!?;:\"'()[]") for x in scene.get("highlight_words",[])}
        if not highlight:
            highlight={x.lower().strip(".,!?;:\"'()[]") for x in words if len(x.strip(".,!?;:")) >= 7}
        layer=Image.new("RGBA",image.size,(0,0,0,0)); draw=ImageDraw.Draw(layer)
        widths=[draw.textbbox((0,0),word,font=font)[2] for word in words]
        spaces=max(8,int(font_size*.32))
        total=sum(widths)+spaces*(len(words)-1)
        max_width=int(w*.90)
        if total>max_width:
            scale=max_width/total
            font=_font(max(18,int(font_size*scale)),True)
            widths=[draw.textbbox((0,0),word,font=font)[2] for word in words]
            spaces=max(6,int(font_size*scale*.32)); total=sum(widths)+spaces*(len(words)-1)
        x=(w-total)//2
        bbox_h=int(font_size*1.55)
        y=int(h*.865)
        pad_x=int(font_size*.42); pad_y=int(font_size*.22)
        draw.rounded_rectangle((x-pad_x,y-pad_y,x+total+pad_x,y+bbox_h),radius=int(font_size*.28),fill=(18,22,34,205))
        for word,ww in zip(words,widths):
            key=word.lower().strip(".,!?;:\"'()[]")
            color=ACCENT if key in highlight else (255,255,255)
            draw.text((x,y),word,font=font,fill=color,stroke_width=0)
            x+=ww+spaces
        image.alpha_composite(layer)

    def render_preview(self, path: Path | None = None, columns: int = 3) -> Path:
        cols=max(1,columns); rows=math.ceil(len(self.timeline)/cols)
        thumb_w=min(640,max(320,self.width//2)); thumb_h=int(thumb_w*self.height/self.width)
        sheet=Image.new("RGB",(cols*thumb_w,rows*(thumb_h+34)),(238,240,244))
        draw=ImageDraw.Draw(sheet)
        for i,span in enumerate(self.timeline):
            frame=self.render_frame(span.start+span.duration*.5).resize((thumb_w,thumb_h),Image.Resampling.LANCZOS)
            x=(i%cols)*thumb_w; y=(i//cols)*(thumb_h+34)
            sheet.paste(frame,(x,y))
            label=str(span.scene.get("label",f"Scene {i+1}"))
            draw.text((x+10,y+thumb_h+7),f"{i+1:02d}  {label[:64]}",fill=(25,30,42),font=_font(17))
        out=path or self.output.with_name(self.output.stem+"-preview.jpg")
        out.parent.mkdir(parents=True,exist_ok=True)
        sheet.save(out,quality=90)
        return out

    def render(self) -> tuple[Path, Path]:
        self.output.parent.mkdir(parents=True,exist_ok=True)
        preview=self.render_preview()
        cmd=[self.ffmpeg,"-y","-hide_banner","-loglevel","error",
             "-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24",
             "-s",f"{self.width}x{self.height}","-r",str(self.fps),"-i","pipe:0"]
        if self.voiceover:
            cmd += ["-i",str(self.voiceover)]
        if self.music:
            if not self.music.exists():
                raise FileNotFoundError(f"Music file not found: {self.music}")
            cmd += ["-stream_loop","-1","-i",str(self.music)]
        cmd += ["-map","0:v:0","-c:v","libx264","-preset",str(self.project.get("preset","medium")),
                "-crf",str(int(self.project.get("crf",19))),"-pix_fmt","yuv420p"]
        if self.voiceover and self.music:
            cmd += ["-filter_complex",f"[1:a]volume=1.0[voice];[2:a]volume={self.music_volume}[music];[voice][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                    "-map","[aout]","-c:a","aac","-b:a","192k"]
        elif self.voiceover:
            cmd += ["-map","1:a:0","-c:a","aac","-b:a","192k"]
        elif self.music:
            cmd += ["-map","1:a:0","-af",f"volume={self.music_volume}","-c:a","aac","-b:a","192k"]
        cmd += ["-movflags","+faststart","-shortest",str(self.output)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for frame_no in range(self.frame_count):
                t=frame_no/self.fps
                frame=self.render_frame(t)
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
        except (BrokenPipeError, OSError):
            proc.stdin.close()
        stderr=proc.stderr.read().decode("utf-8",errors="replace") if proc.stderr else ""
        code=proc.wait()
        if code != 0:
            raise RuntimeError(f"FFmpeg export failed (exit {code}):\n{stderr[-4000:]}")
        return self.output, preview


def load_project(path: str | Path) -> tuple[dict[str, Any], Path]:
    project_path=Path(path).expanduser().resolve()
    if not project_path.exists():
        raise FileNotFoundError(f"Project JSON not found: {project_path}")
    with project_path.open("r",encoding="utf-8") as f:
        project=json.load(f)
    if not isinstance(project,dict):
        raise ValueError("Project root must be a JSON object.")
    return project,project_path.parent


def render_project(project_path: str | Path, preview_only: bool = False) -> tuple[Path, Path]:
    project,base=load_project(project_path)
    renderer=MindoraRenderer(project,base)
    if preview_only:
        preview=renderer.render_preview()
        return preview, preview
    return renderer.render()
