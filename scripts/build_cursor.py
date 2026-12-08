"""
Generator Full Tadpole Cursor Pack (.ani) untuk Windows.
Menghasilkan 13 action kursor untuk varian 'white' dan 'cyan' di:
  ../assets/white/*.ani
  ../assets/cyan/*.ani
Serta preview:
  ../preview.gif
  ../assets/preview_pack.png
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFilter


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
ASSETS_DIR = ROOT_DIR / "assets"

SIZES = (32, 48, 64, 96)
MASTER_SIZE = 384  # 4x dari 96px, 6x dari 64px, 8x dari 48px, 12x dari 32px
MASTER_SCALE = MASTER_SIZE / 64.0


@dataclass(frozen=True)
class ThemeStyle:
    name: str
    arrow_fill: tuple[int, int, int, int]
    arrow_outline: tuple[int, int, int, int]
    arrow_glow: tuple[int, int, int, int]
    hand_fill: tuple[int, int, int, int]
    hand_outline: tuple[int, int, int, int]
    hand_glow: tuple[int, int, int, int]
    hand_ring: tuple[int, int, int]
    accent_fill: tuple[int, int, int, int]
    accent_outline: tuple[int, int, int, int]
    accent_glow: tuple[int, int, int, int]


THEMES = {
    "white": ThemeStyle(
        name="white",
        arrow_fill=(255, 255, 255, 255),
        arrow_outline=(20, 22, 29, 255),
        arrow_glow=(0, 0, 0, 95),
        hand_fill=(145, 238, 255, 255),
        hand_outline=(12, 46, 68, 255),
        hand_glow=(0, 200, 255, 145),
        hand_ring=(0, 185, 245),
        accent_fill=(145, 238, 255, 255),
        accent_outline=(12, 46, 68, 255),
        accent_glow=(0, 200, 255, 120),
    ),
    "cyan": ThemeStyle(
        name="cyan",
        arrow_fill=(190, 248, 255, 255),
        arrow_outline=(12, 52, 74, 255),
        arrow_glow=(0, 210, 255, 135),
        hand_fill=(255, 180, 245, 255),
        hand_outline=(72, 14, 66, 255),
        hand_glow=(255, 80, 220, 145),
        hand_ring=(255, 105, 230),
        accent_fill=(255, 180, 245, 255),
        accent_outline=(72, 14, 66, 255),
        accent_glow=(255, 80, 220, 125),
    ),
}


def tadpole_radius(t: float, head_scale: float = 15.2, tail_scale: float = 2.70) -> float:
    """Profil ketebalan tadpole (C1/C2 continuous) dalam koordinat 64px."""
    t = max(0.0, min(1.0, t))
    if t < 0.44:
        u = t / 0.44
        head = head_scale * (u ** 0.52) * ((1.0 - u) ** 1.45)
    else:
        head = 0.0

    tail_intro = 1.0 - math.exp(-((t / 0.12) ** 2.5))
    tail = tail_scale * tail_intro * ((1.0 - t) ** 1.25)

    if t > 0.96:
        end_u = (1.0 - t) / 0.04
        tail *= max(0.0, math.sin(end_u * math.pi * 0.5)) ** 0.5

    return max(0.0, head + tail * 0.85)


def polygon_from_centerline(
    centerline: list[tuple[float, float]],
    radii: list[float],
) -> list[tuple[float, float]]:
    steps = len(centerline) - 1
    left_pts: list[tuple[float, float]] = []
    right_pts: list[tuple[float, float]] = []

    for i in range(steps + 1):
        if i == 0:
            dx = centerline[1][0] - centerline[0][0]
            dy = centerline[1][1] - centerline[0][1]
        elif i == steps:
            dx = centerline[steps][0] - centerline[steps - 1][0]
            dy = centerline[steps][1] - centerline[steps - 1][1]
        else:
            dx = centerline[i + 1][0] - centerline[i - 1][0]
            dy = centerline[i + 1][1] - centerline[i - 1][1]

        norm = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / norm, dx / norm
        r = radii[i]
        cx, cy = centerline[i]
        left_pts.append((cx + nx * r, cy + ny * r))
        right_pts.append((cx - nx * r, cy - ny * r))

    return left_pts + list(reversed(right_pts))


def build_tadpole_poly_64(
    tip_64: tuple[float, float],
    angle_deg: float,
    length_64: float,
    phase: float,
    amp_64: float = 6.0,
    head_scale: float = 15.2,
    tail_scale: float = 2.70,
    steps: int = 120,
) -> tuple[list[tuple[float, float]], tuple[float, float]]:
    """Bangun poligon tadpole dalam koordinat MASTER_SIZE."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux
    tx, ty = tip_64

    centerline: list[tuple[float, float]] = []
    radii: list[float] = []
    anchor_t = 0.22

    for i in range(steps + 1):
        t = i / steps
        d = length_64 * t
        if t <= anchor_t:
            off = 0.0
        else:
            s = (t - anchor_t) / (1.0 - anchor_t)
            env = math.sin(s * math.pi * 0.5) ** 1.65
            off = amp_64 * env * math.sin(phase - s * 1.75 * math.pi)

        cx = (tx + ux * d + vx * off) * MASTER_SCALE
        cy = (ty + uy * d + vy * off) * MASTER_SCALE
        centerline.append((cx, cy))
        radii.append(tadpole_radius(t, head_scale, tail_scale) * MASTER_SCALE)

    poly = polygon_from_centerline(centerline, radii)
    head_center = (
        (tx + ux * (length_64 * 0.13)) * MASTER_SCALE,
        (ty + uy * (length_64 * 0.13)) * MASTER_SCALE,
    )
    return poly, head_center


def composite_styled_shape(
    canvas: Image.Image,
    draw_fn: Callable[[ImageDraw.ImageDraw], None],
    poly_for_stroke: list[tuple[float, float]] | None,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    glow: tuple[int, int, int, int],
    stroke_px_64: float = 1.55,
    taper_tail: bool = True,
) -> Image.Image:
    """Gambar shadow/glow, outline, dan isi ke atas kanvas MASTER_SIZE."""
    # Shadow / glow
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sh)
    if poly_for_stroke is not None:
        sdx = 1.8 * MASTER_SCALE
        sdy = 2.6 * MASTER_SCALE
        sdraw.polygon([(x + sdx, y + sdy) for x, y in poly_for_stroke], fill=glow)
    else:
        draw_fn(sdraw)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=2.1 * MASTER_SCALE))
    canvas = Image.alpha_composite(canvas, sh)

    # Outline
    ol = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(ol)
    stroke_w = stroke_px_64 * MASTER_SCALE
    if poly_for_stroke is not None:
        odraw.polygon(poly_for_stroke, fill=outline)
        n_pts = len(poly_for_stroke)
        for i in range(n_pts):
            p1 = poly_for_stroke[i]
            p2 = poly_for_stroke[(i + 1) % n_pts]
            if taper_tail:
                dist = abs(i - n_pts // 2) / (n_pts // 2)
                taper = 0.55 + 0.45 * min(1.0, dist * 2.2)
            else:
                taper = 1.0
            odraw.line([p1, p2], fill=outline, width=max(1, int(stroke_w * 2 * taper)))
    canvas = Image.alpha_composite(canvas, ol)

    # Fill
    bd = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bd)
    draw_fn(bdraw)
    return Image.alpha_composite(canvas, bd)


def draw_tadpole(
    canvas: Image.Image,
    tip_64: tuple[float, float],
    angle_deg: float,
    length_64: float,
    phase: float,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    glow: tuple[int, int, int, int],
    amp_64: float = 6.0,
    head_scale: float = 15.2,
    tail_scale: float = 2.70,
    stroke_px_64: float = 1.55,
    ring_color: tuple[int, int, int] | None = None,
) -> Image.Image:
    poly, head_center = build_tadpole_poly_64(
        tip_64, angle_deg, length_64, phase, amp_64, head_scale, tail_scale
    )

    if ring_color is not None:
        ring = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        rdraw = ImageDraw.Draw(ring)
        pulse = 0.5 + 0.5 * math.sin(phase)
        hx, hy = head_center
        rr = (7.2 + 1.8 * pulse) * MASTER_SCALE
        ra = int(135 + 90 * (1.0 - pulse))
        rw = max(1, int(1.3 * MASTER_SCALE))
        rdraw.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=(*ring_color, ra), width=rw)
        canvas = Image.alpha_composite(canvas, ring)

    def _fill(d: ImageDraw.ImageDraw) -> None:
        d.polygon(poly, fill=fill)
        hx, hy = head_center
        hr = (1.7 * (head_scale / 15.2)) * MASTER_SCALE
        d.ellipse([hx - hr * 1.4, hy - hr * 1.0, hx + hr * 0.8, hy + hr * 0.7], fill=(255, 255, 255, 255))

    return composite_styled_shape(canvas, _fill, poly, fill, outline, glow, stroke_px_64, taper_tail=True)


def draw_orbit_tadpole(
    canvas: Image.Image,
    center_64: tuple[float, float],
    orbit_r_64: float,
    phase: float,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    glow: tuple[int, int, int, int],
    head_scale: float = 12.0,
    tail_scale: float = 2.3,
    stroke_px_64: float = 1.35,
    arc_rad: float = 1.38 * math.pi,
) -> Image.Image:
    """Tadpole melengkung yang berenang memutar mengejar ekornya."""
    steps = 110
    cx0, cy0 = center_64
    centerline: list[tuple[float, float]] = []
    radii: list[float] = []

    for i in range(steps + 1):
        t = i / steps
        ang = phase - t * arc_rad
        wiggle = (0.9 * (t ** 1.4)) * math.sin(phase * 2.0 - t * 2.2 * math.pi)
        r_orbit = (orbit_r_64 + wiggle) * MASTER_SCALE
        x = cx0 * MASTER_SCALE + r_orbit * math.cos(ang)
        y = cy0 * MASTER_SCALE + r_orbit * math.sin(ang)
        centerline.append((x, y))
        radii.append(tadpole_radius(t, head_scale, tail_scale) * MASTER_SCALE)

    poly = polygon_from_centerline(centerline, radii)
    head_ang = phase - 0.13 * arc_rad
    hx = cx0 * MASTER_SCALE + orbit_r_64 * MASTER_SCALE * math.cos(head_ang)
    hy = cy0 * MASTER_SCALE + orbit_r_64 * MASTER_SCALE * math.sin(head_ang)

    def _fill(d: ImageDraw.ImageDraw) -> None:
        d.polygon(poly, fill=fill)
        hr = 1.4 * (head_scale / 12.0) * MASTER_SCALE
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255, 255))

    return composite_styled_shape(canvas, _fill, poly, fill, outline, glow, stroke_px_64, taper_tail=True)


def draw_stroke_and_fill_primitives(
    canvas: Image.Image,
    draw_fn: Callable[[ImageDraw.ImageDraw, float, tuple[int, int, int, int]], None],
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    glow: tuple[int, int, int, int],
    outline_extra_64: float = 1.5,
) -> Image.Image:
    """Helper untuk bentuk vektor umum (IBeam, Crosshair, Badge, Resize)."""
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sh)
    draw_fn(sdraw, outline_extra_64 * MASTER_SCALE, glow)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=1.8 * MASTER_SCALE))
    canvas = Image.alpha_composite(canvas, sh)

    ol = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(ol)
    draw_fn(odraw, outline_extra_64 * MASTER_SCALE, outline)
    canvas = Image.alpha_composite(canvas, ol)

    bd = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bd)
    draw_fn(bdraw, 0.0, fill)
    return Image.alpha_composite(canvas, bd)


# --- Renderers per cursor action (output: (MASTER_SIZE Image, hotspot_64)) ---

def render_arrow(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    c = draw_tadpole(
        c, (4.0, 4.0), 42.0, 58.5, phase,
        theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
        amp_64=6.1, head_scale=15.2, tail_scale=2.70,
    )
    return c, (4.0, 4.0)


def render_hand(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    c = draw_tadpole(
        c, (6.0, 6.0), 42.0, 56.0, phase,
        theme.hand_fill, theme.hand_outline, theme.hand_glow,
        amp_64=7.3, head_scale=15.2, tail_scale=2.70,
        ring_color=theme.hand_ring,
    )
    return c, (6.0, 6.0)


def render_wait(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    c = draw_orbit_tadpole(
        c, (32.0, 32.0), 17.5, phase,
        theme.accent_fill, theme.accent_outline, theme.accent_glow,
        head_scale=13.0, tail_scale=2.5, stroke_px_64=1.45,
    )
    return c, (32.0, 32.0)


def render_app_starting(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    c = draw_tadpole(
        c, (4.0, 4.0), 42.0, 40.0, phase,
        theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
        amp_64=4.2, head_scale=13.5, tail_scale=2.35,
    )
    # Tadpole mini berputar di kanan bawah tanpa bertabrakan dengan ekor
    c = draw_orbit_tadpole(
        c, (47.5, 47.5), 9.5, -phase * 2.0,
        theme.accent_fill, theme.accent_outline, theme.accent_glow,
        head_scale=7.8, tail_scale=1.55, stroke_px_64=1.1,
    )
    return c, (4.0, 4.0)


def render_ibeam(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    sway = 1.3 * math.sin(phase)

    def _draw_beam(d: ImageDraw.ImageDraw, extra: float, col: tuple[int, int, int, int]) -> None:
        w = 2.4 * MASTER_SCALE + extra * 2.0
        cx = 32.0 * MASTER_SCALE
        top_y = 11.0 * MASTER_SCALE
        bot_y = 53.0 * MASTER_SCALE

        # Batang utama melengkung tipis halus
        pts = []
        for i in range(25):
            t = i / 24
            y = top_y + (bot_y - top_y) * t
            x = cx + (sway * math.sin(t * math.pi) * 0.7) * MASTER_SCALE
            pts.append((x, y))
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=col, width=max(1, int(w)))

        # Serif atas & bawah
        sw = 7.5 * MASTER_SCALE
        d.line([(cx - sw, top_y), (cx + sw, top_y)], fill=col, width=max(1, int(w)))
        d.line([(cx - sw, bot_y), (cx + sw, bot_y)], fill=col, width=max(1, int(w)))

        # Kepala tadpole mini di puncak atas sebagai aksen tema
        hr = 3.2 * MASTER_SCALE + extra
        d.ellipse([cx - hr, top_y - hr * 0.75, cx + hr, top_y + hr * 0.75], fill=col)
        for px, py in [(cx - sw, top_y), (cx + sw, top_y), (cx - sw, bot_y), (cx + sw, bot_y)]:
            r_cap = w * 0.5
            d.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=col)

    c = draw_stroke_and_fill_primitives(
        c, _draw_beam, theme.arrow_fill, theme.arrow_outline, theme.arrow_glow, outline_extra_64=1.35
    )
    return c, (32.0, 32.0)


def render_no(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    # Tadpole warna coral-merah + ekor getar cepat
    c = draw_tadpole(
        c, (4.0, 4.0), 42.0, 40.0, phase * 2.0,
        (255, 118, 125, 255), (82, 16, 24, 255), (255, 70, 85, 135),
        amp_64=2.8, head_scale=13.2, tail_scale=2.25,
    )

    # Badge larangan di kanan bawah
    bx, by = 47.0 * MASTER_SCALE, 47.0 * MASTER_SCALE
    br = 10.5 * MASTER_SCALE
    pulse = 1.0 + 0.06 * math.sin(phase * 2.0)
    br *= pulse

    def _draw_ban(d: ImageDraw.ImageDraw, extra: float, col: tuple[int, int, int, int]) -> None:
        r = br + extra
        lw = max(1, int(2.7 * MASTER_SCALE + extra * 1.4))
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=col, width=lw)
        off = r * 0.62
        d.line([(bx - off, by - off), (bx + off, by + off)], fill=col, width=lw)

    c = draw_stroke_and_fill_primitives(
        c, _draw_ban, (255, 85, 95, 255), (75, 14, 22, 255), (255, 50, 70, 130), outline_extra_64=1.2
    )
    return c, (4.0, 4.0)


def render_help(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    c = draw_tadpole(
        c, (4.0, 4.0), 42.0, 40.0, phase,
        theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
        amp_64=4.2, head_scale=13.5, tail_scale=2.35,
    )

    # Tanda tanya '?' vektor di kanan bawah yang mengambang halus
    bob = 1.4 * math.sin(phase) * MASTER_SCALE
    qx, qy = 47.5 * MASTER_SCALE, 41.5 * MASTER_SCALE + bob

    def _draw_q(d: ImageDraw.ImageDraw, extra: float, col: tuple[int, int, int, int]) -> None:
        lw = max(1, int(3.0 * MASTER_SCALE + extra * 1.8))
        r = 6.2 * MASTER_SCALE
        # Lengkungan atas '?'
        pts = []
        for i in range(21):
            ang = math.radians(-165 + i * (255 / 20))
            pts.append((qx + r * math.cos(ang), qy + r * math.sin(ang)))
        pts.append((qx, qy + r * 1.35))
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=col, width=lw)
        for px, py in [pts[0], pts[-1]]:
            rc = lw * 0.5
            d.ellipse([px - rc, py - rc, px + rc, py + rc], fill=col)
        # Titik bawah '?'
        dr = 1.9 * MASTER_SCALE + extra
        dy = qy + r * 2.15
        d.ellipse([qx - dr, dy - dr, qx + dr, dy + dr], fill=col)

    c = draw_stroke_and_fill_primitives(
        c, _draw_q, theme.accent_fill, theme.accent_outline, theme.accent_glow, outline_extra_64=1.25
    )
    return c, (4.0, 4.0)


def render_crosshair(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    pulse = 1.4 * math.sin(phase)

    def _draw_cross(d: ImageDraw.ImageDraw, extra: float, col: tuple[int, int, int, int]) -> None:
        cx, cy = 32.0 * MASTER_SCALE, 32.0 * MASTER_SCALE
        inner = (6.5 + pulse * 0.5) * MASTER_SCALE
        outer = (22.0 + pulse) * MASTER_SCALE
        lw = max(1, int(2.6 * MASTER_SCALE + extra * 1.8))
        segs = [
            ((cx - outer, cy), (cx - inner, cy)),
            ((cx + inner, cy), (cx + outer, cy)),
            ((cx, cy - outer), (cx, cy - inner)),
            ((cx, cy + inner), (cx, cy + outer)),
        ]
        for p1, p2 in segs:
            d.line([p1, p2], fill=col, width=lw)
            rc = lw * 0.5
            d.ellipse([p1[0] - rc, p1[1] - rc, p1[0] + rc, p1[1] + rc], fill=col)
            d.ellipse([p2[0] - rc, p2[1] - rc, p2[0] + rc, p2[1] + rc], fill=col)

        dot_r = 2.4 * MASTER_SCALE + extra
        d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=col)

    c = draw_stroke_and_fill_primitives(
        c, _draw_cross, theme.arrow_fill, theme.arrow_outline, theme.arrow_glow, outline_extra_64=1.3
    )
    return c, (32.0, 32.0)


def render_size_two_way(
    theme: ThemeStyle, phase: float, angle_deg: float
) -> tuple[Image.Image, tuple[float, float]]:
    """Dua tadpole mini saling membelakangi untuk Resize (NS/WE/NWSE/NESW)."""
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    breathe = 1.8 * math.sin(phase)
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)

    dist = 24.5 + breathe
    tip1 = (32.0 + ux * dist, 32.0 + uy * dist)
    tip2 = (32.0 - ux * dist, 32.0 - uy * dist)

    # Masing-masing menghadap keluar (angle + 180 dan angle)
    c = draw_tadpole(
        c, tip1, angle_deg + 180.0, 22.5, phase,
        theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
        amp_64=2.2, head_scale=11.0, tail_scale=2.2, stroke_px_64=1.25,
    )
    c = draw_tadpole(
        c, tip2, angle_deg, 22.5, phase + math.pi,
        theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
        amp_64=2.2, head_scale=11.0, tail_scale=2.2, stroke_px_64=1.25,
    )
    return c, (32.0, 32.0)


def render_size_all(theme: ThemeStyle, phase: float) -> tuple[Image.Image, tuple[float, float]]:
    """4 tadpole mini mengarah ke 4 penjuru untuk Move (SizeAll)."""
    c = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    breathe = 1.6 * math.sin(phase)
    dist = 24.5 + breathe
    for idx, ang in enumerate((0.0, 90.0, 180.0, 270.0)):
        rad = math.radians(ang)
        tip = (32.0 + math.cos(rad) * dist, 32.0 + math.sin(rad) * dist)
        c = draw_tadpole(
            c, tip, ang + 180.0, 19.5, phase + idx * (math.pi * 0.5),
            theme.arrow_fill, theme.arrow_outline, theme.arrow_glow,
            amp_64=1.7, head_scale=9.8, tail_scale=2.0, stroke_px_64=1.2,
        )
    return c, (32.0, 32.0)


# --- Binary .CUR / .ANI encoders ---

def image_to_cur_bytes(images_with_hotspots: list[tuple[Image.Image, tuple[int, int]]]) -> bytes:
    count = len(images_with_hotspots)
    icondir = struct.pack("<HHH", 0, 2, count)
    entries = []
    data_blobs = []
    offset = 6 + 16 * count

    for img, (hx, hy) in images_with_hotspots:
        rgba = img.convert("RGBA")
        w, h = rgba.size
        bmp_header = struct.pack("<IIIHHIIIIII", 40, w, h * 2, 1, 32, 0, w * h * 4, 0, 0, 0, 0)

        px = rgba.load()
        xor_rows = bytearray()
        and_rows = bytearray()
        and_row_stride = ((w + 31) // 32) * 4

        for y in range(h - 1, -1, -1):
            and_row = bytearray(and_row_stride)
            for x in range(w):
                r, g, b, a = px[x, y]
                xor_rows.extend((b, g, r, a))
                if a == 0:
                    and_row[x // 8] |= 1 << (7 - (x % 8))
            and_rows.extend(and_row)

        dib = bmp_header + bytes(xor_rows) + bytes(and_rows)
        entry = struct.pack(
            "<BBBBHHII",
            0 if w >= 256 else w,
            0 if h >= 256 else h,
            0, 0, hx, hy, len(dib), offset,
        )
        entries.append(entry)
        data_blobs.append(dib)
        offset += len(dib)

    return icondir + b"".join(entries) + b"".join(data_blobs)


def make_riff_chunk(tag: bytes, payload: bytes) -> bytes:
    pad = b"\x00" if len(payload) % 2 == 1 else b""
    return tag + struct.pack("<I", len(payload)) + payload + pad


def frames_to_ani_bytes(cur_frames: list[bytes], jif_rate: int) -> bytes:
    n_frames = len(cur_frames)
    anih_payload = struct.pack("<9I", 36, n_frames, n_frames, 0, 0, 0, 0, jif_rate, 1)
    anih_chunk = make_riff_chunk(b"anih", anih_payload)
    inam = make_riff_chunk(b"INAM", b"Spermie Cursor Pack\x00")
    iart = make_riff_chunk(b"IART", b"Custom Generated\x00")
    info_list = make_riff_chunk(b"LIST", b"INFO" + inam + iart)
    icon_chunks = b"".join(make_riff_chunk(b"icon", cur) for cur in cur_frames)
    fram_list = make_riff_chunk(b"LIST", b"fram" + icon_chunks)
    return make_riff_chunk(b"RIFF", b"ACON" + info_list + anih_chunk + fram_list)


def build_cursor_file(
    out_path: Path,
    render_fn: Callable[[float], tuple[Image.Image, tuple[float, float]]],
    num_frames: int = 16,
    jif_rate: int = 3,
) -> list[Image.Image]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cur_frames: list[bytes] = []
    preview_64: list[Image.Image] = []

    for i in range(num_frames):
        phase = 2.0 * math.pi * (i / num_frames)
        master_img, (hx64, hy64) = render_fn(phase)

        multi_res: list[tuple[Image.Image, tuple[int, int]]] = []
        for sz in SIZES:
            resized = master_img.resize((sz, sz), Image.Resampling.LANCZOS)
            scale = sz / 64.0
            hotspot = (
                max(0, min(sz - 1, round(hx64 * scale))),
                max(0, min(sz - 1, round(hy64 * scale))),
            )
            multi_res.append((resized, hotspot))
            if sz == 64:
                preview_64.append(resized)
        cur_frames.append(image_to_cur_bytes(multi_res))

    out_path.write_bytes(frames_to_ani_bytes(cur_frames, jif_rate=jif_rate))
    return preview_64


CURSOR_SPECS: list[tuple[str, int, Callable[[ThemeStyle, float], tuple[Image.Image, tuple[float, float]]]]] = [
    ("Arrow", 3, render_arrow),
    ("Hand", 2, render_hand),
    ("Wait", 2, render_wait),
    ("AppStarting", 3, render_app_starting),
    ("IBeam", 3, render_ibeam),
    ("No", 2, render_no),
    ("Help", 3, render_help),
    ("Crosshair", 3, render_crosshair),
    ("SizeNS", 3, lambda t, p: render_size_two_way(t, p, 90.0)),
    ("SizeWE", 3, lambda t, p: render_size_two_way(t, p, 0.0)),
    ("SizeNWSE", 3, lambda t, p: render_size_two_way(t, p, 45.0)),
    ("SizeNESW", 3, lambda t, p: render_size_two_way(t, p, -45.0)),
    ("SizeAll", 3, render_size_all),
]


def save_pack_previews(
    white_previews: dict[str, list[Image.Image]],
    cyan_previews: dict[str, list[Image.Image]],
) -> None:
    """Buat preview_pack.png (semua 13 action) & preview.gif (showcase animasi)."""
    cell = 96
    pad = (cell - 64) // 2

    # 1. PNG grid semua 13 action (baris 1: White di light, baris 2: White di dark, baris 3: Cyan di dark)
    names = [name for name, _, _ in CURSOR_SPECS]
    cols = len(names)
    sheet = Image.new("RGBA", (cell * cols, cell * 3), (24, 26, 32, 255))
    sdraw = ImageDraw.Draw(sheet)
    sdraw.rectangle([0, 0, cell * cols, cell], fill=(244, 246, 250, 255))
    sdraw.rectangle([0, cell, cell * cols, cell * 2], fill=(22, 25, 33, 255))
    sdraw.rectangle([0, cell * 2, cell * cols, cell * 3], fill=(14, 18, 26, 255))

    for idx, name in enumerate(names):
        wf = white_previews[name][2]
        cf = cyan_previews[name][2]
        sheet.alpha_composite(wf, (idx * cell + pad, pad))
        sheet.alpha_composite(wf, (idx * cell + pad, cell + pad))
        sheet.alpha_composite(cf, (idx * cell + pad, cell * 2 + pad))

    sheet.save(ASSETS_DIR / "preview_pack.png")

    # 2. Animated GIF showcase: Arrow, Hand, Wait, AppStarting, IBeam, No, Help, SizeAll
    showcase = ["Arrow", "Hand", "Wait", "AppStarting", "IBeam", "No", "Help", "SizeAll"]
    gif_frames: list[Image.Image] = []
    for f_idx in range(16):
        board = Image.new("RGBA", (cell * len(showcase), cell * 2), (24, 26, 32, 255))
        bdraw = ImageDraw.Draw(board)
        bdraw.rectangle([0, 0, cell * len(showcase), cell], fill=(244, 246, 250, 255))
        bdraw.rectangle([0, cell, cell * len(showcase), cell * 2], fill=(18, 22, 30, 255))

        for c_idx, name in enumerate(showcase):
            wf = white_previews[name][f_idx]
            cf = cyan_previews[name][f_idx]
            board.alpha_composite(wf, (c_idx * cell + pad, pad))
            board.alpha_composite(cf, (c_idx * cell + pad, cell + pad))

        gif_frames.append(board.convert("P", palette=Image.Palette.ADAPTIVE))

    gif_frames[0].save(
        ROOT_DIR / "preview.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=50,
        loop=0,
        disposal=2,
    )


def main() -> None:
    previews_by_theme: dict[str, dict[str, list[Image.Image]]] = {}

    for theme_name, theme in THEMES.items():
        theme_previews: dict[str, list[Image.Image]] = {}
        theme_dir = ASSETS_DIR / theme_name
        for cursor_name, jif_rate, fn in CURSOR_SPECS:
            out_file = theme_dir / f"{cursor_name}.ani"
            theme_previews[cursor_name] = build_cursor_file(
                out_file,
                lambda p, _t=theme, _fn=fn: _fn(_t, p),
                num_frames=16,
                jif_rate=jif_rate,
            )
            print(f"Generated: {out_file}")
        previews_by_theme[theme_name] = theme_previews

    save_pack_previews(previews_by_theme["white"], previews_by_theme["cyan"])
    print(f"Generated: {ROOT_DIR / 'preview.gif'}")
    print(f"Generated: {ASSETS_DIR / 'preview_pack.png'}")


if __name__ == "__main__":
    main()
