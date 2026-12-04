#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
christmas_room.py - Uma sala de Natal em pixel art, animada, feita em Python + numpy.

Inspirada em videos de referencia (arvores e cenas de Natal feitas em codigo),
mas com codigo 100% original.

Uso:
    python christmas_room.py                # abre a janela animada
    python christmas_room.py --gif cena.gif # grava um GIF sem abrir janela
    python christmas_room.py --png cena.png # salva um quadro em PNG

Controles na janela: ESC ou Q sai, S salva um print (screenshot.png).
"""

import argparse
import math
import time

import numpy as np

W, H = 192, 108          # resolucao logica (pixel art)
WALL_BOTTOM = 76         # onde a parede encontra o chao

# ---------------------------------------------------------------- paletas
WALL_TOP = np.array([0.16, 0.10, 0.09])
WALL_BOT = np.array([0.24, 0.15, 0.11])
FLOOR_A = np.array([0.30, 0.19, 0.11])
FLOOR_B = np.array([0.25, 0.15, 0.09])
SKY_TOP = np.array([0.02, 0.03, 0.10])
SKY_BOT = np.array([0.10, 0.14, 0.28])
GREEN = np.array([0.10, 0.42, 0.16])
GREEN_D = np.array([0.05, 0.26, 0.10])
GOLD = np.array([0.95, 0.75, 0.25])
LIGHT_COLORS = [
    np.array([1.00, 0.25, 0.25]),
    np.array([1.00, 0.85, 0.30]),
    np.array([0.35, 0.70, 1.00]),
    np.array([0.45, 1.00, 0.45]),
    np.array([1.00, 0.45, 0.90]),
]


def rect(img, x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = color


def circle(img, cx, cy, r, color):
    x0, x1 = max(0, int(cx - r)), min(W, int(cx + r) + 1)
    y0, y1 = max(0, int(cy - r)), min(H, int(cy + r) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    img[y0:y1, x0:x1][mask] = color


def vgrad(x0, y0, x1, y1, top, bottom):
    ys = np.linspace(0, 1, max(1, y1 - y0))[:, None, None]
    return top * (1 - ys) + bottom * ys


# ------------------------------------------------------------ cena estatica
def build_base():
    """Monta o fundo estatico: parede, chao, janela, arvore, lareira, tapete."""
    img = np.zeros((H, W, 3), dtype=np.float32)

    # parede com gradiente vertical
    img[0:WALL_BOTTOM, :] = vgrad(0, 0, W, WALL_BOTTOM, WALL_TOP, WALL_BOT)
    # rodape
    rect(img, 0, WALL_BOTTOM - 2, W, WALL_BOTTOM, (0.12, 0.07, 0.06))

    # chao de madeira (tabuas horizontais)
    for i, y in enumerate(range(WALL_BOTTOM, H, 4)):
        rect(img, 0, y, W, min(y + 4, H), FLOOR_A if i % 2 == 0 else FLOOR_B)
    for y in range(WALL_BOTTOM + 3, H, 4):
        rect(img, 0, y, W, y + 1, (0.14, 0.09, 0.06))

    # ---------------- janela (centro) ----------------
    wx0, wy0, wx1, wy1 = 88, 12, 138, 62
    rect(img, wx0 - 3, wy0 - 3, wx1 + 3, wy1 + 3, (0.30, 0.18, 0.10))  # marco
    # ceu noturno
    img[wy0:wy1, wx0:wx1] = vgrad(wx0, wy0, wx1, wy1, SKY_TOP, SKY_BOT)
    # colinas distantes com neve
    yy, xx = np.mgrid[wy0:wy1, wx0:wx1]
    hill = 0.55 + 0.18 * np.sin((xx - wx0) / 9.0)
    in_hill = yy > wy0 + (wy1 - wy0) * hill
    img[wy0:wy1, wx0:wx1][in_hill] = (0.75, 0.80, 0.90)
    # pinheiros distantes
    for px in (wx0 + 6, wx0 + 20, wx0 + 38):
        ph = 10 + (px % 5)
        for k in range(ph):
            half = (k * 2) // 3
            rect(img, px - half, wy1 - 4 - ph + k, px + half + 1, wy1 - 3 - ph + k,
                 (0.06, 0.16, 0.14))
    # divisor da janela
    rect(img, (wx0 + wx1) // 2 - 1, wy0, (wx0 + wx1) // 2 + 1, wy1, (0.30, 0.18, 0.10))
    rect(img, wx0, (wy0 + wy1) // 2 - 1, wx1, (wy0 + wy1) // 2 + 1, (0.30, 0.18, 0.10))
    # peitoril com neve
    rect(img, wx0 - 4, wy1 + 3, wx1 + 4, wy1 + 6, (0.36, 0.22, 0.12))
    rect(img, wx0 - 4, wy1 + 3, wx1 + 4, wy1 + 4, (0.85, 0.88, 0.95))

    # ---------------- arvore (esquerda) ----------------
    cx = 46
    tiers = [(26, 46, 13), (38, 60, 19), (52, 74, 25), (66, 88, 31)]
    rng = np.random.default_rng(7)
    for (top, bot, hw) in tiers:
        for y in range(top, bot):
            half = max(1, int(hw * (y - top) / (bot - top)))
            noise = rng.random((1, half * 2 + 1, 1)) * 0.25
            shade = np.where(rng.random((1, half * 2 + 1, 1)) > 0.5, GREEN, GREEN_D)
            row = np.clip(shade + noise - 0.12, 0, 1)
            img[y, cx - half:cx + half + 1] = row
        # neve na borda inferior da camada
        half = hw
        rect(img, cx - half, bot - 1, cx + half + 1, bot,
             np.array([0.85, 0.88, 0.95]) * 0.9)
    # tronco e saia (elipse baixa)
    rect(img, cx - 3, 88, cx + 3, 94, (0.25, 0.14, 0.08))
    yy, xx = np.mgrid[0:H, 0:W]
    skirt = ((xx - cx) / 13.0) ** 2 + ((yy - 96) / 4.0) ** 2 <= 1
    img[skirt] = (0.55, 0.12, 0.14)
    skirt_in = ((xx - cx) / 10.0) ** 2 + ((yy - 96) / 3.0) ** 2 <= 1
    img[skirt_in] = (0.68, 0.18, 0.20)

    # ---------------- lareira (direita) ----------------
    fx0, fy0, fx1, fy1 = 150, 38, 188, 90
    # tijolos
    for y in range(fy0, fy1, 4):
        off = 3 if (y // 4) % 2 else 0
        for x in range(fx0 - 4 + off, fx1 + 4, 8):
            rect(img, x, y, x + 7, y + 3, (0.42, 0.20, 0.14))
    rect(img, fx0 - 6, fy0 - 4, fx1 + 6, fy0, (0.35, 0.21, 0.12))   # mantel
    rect(img, fx0 + 4, fy0 + 6, fx1 - 4, fy1, (0.05, 0.03, 0.03))   # boca
    # arco de tijolo claro
    rect(img, fx0 - 2, fy0, fx1 + 2, fy0 + 6, (0.48, 0.24, 0.16))
    rect(img, fx0 + 4, fy0 + 6, fx1 - 4, fy1, (0.04, 0.02, 0.02))
    # troncos
    rect(img, fx0 + 6, fy1 - 6, fx1 - 6, fy1 - 3, (0.28, 0.15, 0.07))
    rect(img, fx0 + 9, fy1 - 9, fx1 - 3, fy1 - 6, (0.22, 0.12, 0.06))
    # meias no mantel
    for i, sx in enumerate((fx0 + 3, fx0 + 15, fx0 + 27)):
        col = [(0.7, 0.1, 0.12), (0.1, 0.4, 0.15), (0.15, 0.25, 0.65)][i]
        rect(img, sx, fy0 - 1, sx + 5, fy0 + 7, col)
        rect(img, sx, fy0 + 5, sx + 7, fy0 + 7, col)
        rect(img, sx, fy0 - 1, sx + 5, fy0 + 1, (0.9, 0.9, 0.92))
    # velas no mantel
    for vx in (fx0 - 3, fx1 + 1):
        rect(img, vx, fy0 - 9, vx + 3, fy0 - 4, (0.92, 0.88, 0.80))

    # guirlanda na parede acima da lareira
    gx, gy = 169, 18
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2)
    ring = (dist >= 6) & (dist <= 9)
    img[ring] = GREEN_D
    img[(dist >= 6.5) & (dist <= 8) & (yy < gy)] = GREEN
    circle(img, gx, gy + 8, 2, (0.75, 0.12, 0.14))  # laco

    # ---------------- tapete ----------------
    yy, xx = np.mgrid[0:H, 0:W]
    el = ((xx - 96) / 42.0) ** 2 + ((yy - 98) / 9.0) ** 2
    img[el <= 1.0] = (0.45, 0.14, 0.14)
    img[(el <= 1.0) & (el > 0.72)] = (0.62, 0.45, 0.25)
    img[el <= 0.35] = (0.35, 0.10, 0.12)

    # ---------------- presentes ----------------
    def gift(x, y, w, h, box, ribbon):
        box = np.array(box)
        rect(img, x, y, x + w, y + h, box)
        rect(img, x - 1, y - 2, x + w + 1, y, np.clip(box * 1.15, 0, 1))
        rect(img, x + w // 2, y - 2, x + w // 2 + 1, y + h, ribbon)
        rect(img, x, y + h // 3, x + w, y + h // 3 + 1, ribbon)

    gift(14, 86, 9, 7, (0.70, 0.15, 0.18), (0.95, 0.80, 0.30))
    gift(70, 88, 8, 6, (0.18, 0.30, 0.70), (0.90, 0.90, 0.92))
    gift(60, 90, 6, 5, (0.45, 0.20, 0.60), (0.95, 0.80, 0.30))
    gift(128, 94, 7, 5, (0.15, 0.45, 0.25), (0.90, 0.25, 0.25))

    return img


BASE = build_base()

# janela: limites internos (para a neve e a lua)
WIN = (88, 12, 138, 62)
# boca da lareira (para o fogo)
FIRE = (158, 52, 180, 86)
FH, FW = FIRE[3] - FIRE[1], FIRE[2] - FIRE[0]

# luzes da arvore: (x, y, cor, fase)
CX = 46
TREE_LIGHTS = []
_r = np.random.default_rng(21)
for (top, bot, hw) in [(26, 46, 13), (38, 60, 19), (52, 74, 25), (66, 88, 31)]:
    n = 6 + hw // 3
    for _ in range(n):
        y = _r.integers(top + 3, bot - 1)
        half = hw * (y - top) / (bot - top)
        x = CX + int(_r.uniform(-half + 1, half - 1))
        TREE_LIGHTS.append((x, int(y), LIGHT_COLORS[_r.integers(0, 5)],
                            _r.uniform(0, 6.28)))

# luzinhas do teto: (x, y, cor, fase)
CEIL = []
for i, x in enumerate(range(6, W - 5, 7)):
    y = 3 + int(3.5 * math.sin(x / W * math.pi * 4) ** 2)
    CEIL.append((x, y, LIGHT_COLORS[i % 5], x * 0.35))

# digitos 3x5 para o relogio
DIGITS = {
    "0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7),
    "3": (7, 1, 7, 1, 7), "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7),
    "6": (7, 4, 7, 5, 7), "7": (7, 1, 1, 2, 2), "8": (7, 5, 7, 5, 7),
    "9": (7, 5, 7, 1, 7), ":": (0, 2, 0, 2, 0),
}


def draw_text(img, x, y, text, color):
    for ch in text:
        rows = DIGITS[ch]
        for ry, bits in enumerate(rows):
            for rx in range(3):
                if bits & (4 >> rx):
                    img[y + ry, x + rx] = color
        x += 4


# ------------------------------------------------------------- dinamicos
class Snow:
    def __init__(self, n=70):
        x0, y0, x1, y1 = WIN
        r = np.random.default_rng(3)
        self.x = r.uniform(x0 + 1, x1 - 1, n)
        self.y = r.uniform(y0 + 1, y1 - 1, n)
        self.v = r.uniform(4, 11, n)
        self.w = r.uniform(0, 6.28, n)

    def frame(self, t, dt):
        x0, y0, x1, y1 = WIN
        self.y += self.v * dt
        self.x += np.sin(t * 1.5 + self.w) * dt * 3
        over = self.y > y1 - 1
        self.y[over] = y0 + 1
        self.x[over] = np.random.uniform(x0 + 1, x1 - 1, over.sum())
        layer = np.zeros((H, W, 3), dtype=np.float32)
        xi = np.clip(self.x.astype(int), x0 + 1, x1 - 2)
        yi = self.y.astype(int)
        layer[yi, xi] = (0.92, 0.94, 1.0)
        return layer


class Fire:
    def __init__(self):
        self.field = np.zeros((FH, FW), dtype=np.float32)
        self.stops_v = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
        self.stops_c = np.array([
            [0.02, 0.0, 0.0], [0.45, 0.05, 0.02], [0.95, 0.35, 0.05],
            [1.0, 0.75, 0.20], [1.0, 0.95, 0.65],
        ])

    def frame(self):
        noise = np.random.random((FH, FW)).astype(np.float32)
        self.field = self.field * 0.55 + noise * 0.45
        grad = np.linspace(1.0, 0.0, FH)[:, None] ** 1.4      # mais forte embaixo
        flame = np.clip(self.field * 0.55 + grad * (0.35 + 0.30 * self.field), 0, 1)
        flame *= np.clip(grad * 2.2, 0, 1)                   # apaga o topo
        r = np.interp(flame, self.stops_v, self.stops_c[:, 0])
        g = np.interp(flame, self.stops_v, self.stops_c[:, 1])
        b = np.interp(flame, self.stops_v, self.stops_c[:, 2])
        layer = np.zeros((H, W, 3), dtype=np.float32)
        layer[FIRE[1]:FIRE[3], FIRE[0]:FIRE[2], 0] = r
        layer[FIRE[1]:FIRE[3], FIRE[0]:FIRE[2], 1] = g
        layer[FIRE[1]:FIRE[3], FIRE[0]:FIRE[2], 2] = b
        return layer, float(flame[FH // 2:, :].mean())


def star_layer(t):
    layer = np.zeros((H, W, 3), dtype=np.float32)
    pulse = 0.75 + 0.25 * math.sin(t * 2.2)
    cx, cy = CX, 23
    for (dx, dy, s) in [(0, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, 0, 1.0),
                        (1, 0, 1.0), (-1, -1, 0.9), (1, -1, 0.9), (-1, 1, 0.9),
                        (1, 1, 0.9), (0, -2, 0.9), (0, 2, 0.9), (-2, 0, 0.9),
                        (2, 0, 0.9), (0, -4, 0.7), (0, 4, 0.7), (-4, 0, 0.7),
                        (4, 0, 0.7), (0, -3, 0.85), (0, 3, 0.85), (-3, 0, 0.85),
                        (3, 0, 0.85)]:
        x, y = cx + dx, cy + dy
        if 0 <= x < W and 0 <= y < H:
            layer[y, x] = GOLD * s * pulse
    return layer


def lights_layer(t):
    layer = np.zeros((H, W, 3), dtype=np.float32)
    for (x, y, col, ph) in TREE_LIGHTS + CEIL:
        b = 0.25 + 0.75 * max(0.0, math.sin(t * 2.5 + ph)) ** 2
        if 0 <= x < W and 0 <= y < H:
            layer[y, x] = col * b
    return layer


def moon_layer(t):
    layer = np.zeros((H, W, 3), dtype=np.float32)
    circle(layer, 128, 22, 5, (0.95, 0.95, 0.88))
    circle(layer, 126, 21, 4, (0.95, 0.95, 0.88))
    return layer


def cat_layer(t):
    layer = np.zeros((H, W, 3), dtype=np.float32)
    body = np.array([0.72, 0.42, 0.14])
    dark = np.array([0.45, 0.24, 0.08])
    bx, by = 112, 96
    # corpo dormindo (respirando)
    breath = 1 + 0.07 * math.sin(t * 1.8)
    yy, xx = np.mgrid[0:H, 0:W]
    bmask = ((xx - bx) / 9.0) ** 2 + ((yy - by) / (4.5 * breath)) ** 2 <= 1
    layer[bmask] = body
    # listras suaves no lombo
    layer[bmask & (((xx - bx) % 6 == 0) | ((xx - bx) % 6 == 1)) & (yy < by)] = dark
    # rabo enrolado na frente do corpo, ponta mexendo
    wag = int(round(1.5 * math.sin(t * 1.4)))
    for i in range(8):
        layer[by + 3, bx - 6 + i] = dark
    layer[by + 2, bx + 1 + wag] = dark
    layer[by + 1, bx + 2 + wag] = dark
    # cabeca encostada no rabo
    circle(layer, bx - 8, by - 2, 4, body)
    layer[by - 6:by - 4, bx - 11:bx - 9] = body   # orelhas
    layer[by - 6:by - 4, bx - 7:bx - 5] = body
    layer[by - 6:by - 5, bx - 11:bx - 9] = dark
    layer[by - 6:by - 5, bx - 7:bx - 5] = dark
    layer[by - 1, bx - 10:bx - 6] = dark          # olhos fechados
    # "Z" subindo
    for k in range(3):
        ph = (t * 0.35 + k / 3) % 1.0
        zx, zy = bx - 12 + int(ph * 6), by - 9 - int(ph * 10)
        a = 1 - ph
        if 0 <= zx < W - 2 and 0 <= zy < H - 2:
            c = np.array([0.8, 0.85, 1.0]) * a
            layer[zy, zx:zx + 3] = c
            layer[zy + 1, zx + 1] = c
            layer[zy + 2, zx:zx + 3] = c
    return layer


def glow_of_fire(intensity):
    layer = np.zeros((H, W, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - 169) ** 2 + ((yy - 70) * 1.6) ** 2)
    g = np.clip(1 - d / 90, 0, 1) ** 2 * (0.20 + 0.35 * intensity)
    layer[..., 0] = g * 1.0
    layer[..., 1] = g * 0.55
    layer[..., 2] = g * 0.20
    return layer


def render(t, dt, snow, fire):
    img = BASE.copy()
    img = np.clip(img + moon_layer(t), 0, 1)
    img = np.clip(img + snow.frame(t, dt), 0, 1)
    fire_img, inten = fire.frame()
    img[FIRE[1]:FIRE[3], FIRE[0]:FIRE[2]] = fire_img[FIRE[1]:FIRE[3], FIRE[0]:FIRE[2]]
    # troncos por cima do fogo
    rect(img, 160, 80, 178, 83, (0.24, 0.13, 0.06))
    rect(img, 163, 77, 175, 80, (0.18, 0.10, 0.05))
    img = np.clip(img + glow_of_fire(inten), 0, 1)
    img = np.clip(img + star_layer(t), 0, 1)
    img = np.clip(img + lights_layer(t), 0, 1)
    img = np.clip(img + cat_layer(t), 0, 1)
    # relogio digital na parede da lareira, com a hora local
    rect(img, 158, 30, 182, 37, (0.06, 0.05, 0.06))
    draw_text(img, 160, 31, time.strftime("%H"), (0.3, 1.0, 0.4))
    if int(t * 2) % 2 == 0:  # dois pontos piscando
        draw_text(img, 168, 31, ":", (0.3, 1.0, 0.4))
    draw_text(img, 172, 31, time.strftime("%M"), (0.3, 1.0, 0.4))
    return img


def to_uint8(img):
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ modos
def run_window(scale):
    import pygame
    pygame.init()
    screen = pygame.display.set_mode((W * scale, H * scale))
    pygame.display.set_caption("Sala de Natal - pixel art em Python")
    clock = pygame.time.Clock()
    snow, fire = Snow(), Fire()
    t0 = time.time()
    last = t0
    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif ev.key == pygame.K_s:
                    pygame.image.save(screen, "screenshot.png")
                    print("screenshot.png salvo!")
        now = time.time()
        t, dt = now - t0, now - last
        last = now
        frame = to_uint8(render(t, dt, snow, fire))
        surf = pygame.surfarray.make_surface(np.transpose(frame, (1, 0, 2)))
        screen.blit(pygame.transform.scale(surf, (W * scale, H * scale)), (0, 0))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


def export_gif(path, seconds, fps, scale):
    from PIL import Image
    snow, fire = Snow(), Fire()
    frames = []
    n = int(seconds * fps)
    for i in range(n):
        t = i / fps
        img = to_uint8(render(t, 1 / fps, snow, fire))
        im = Image.fromarray(img).resize((W * scale, H * scale), Image.NEAREST)
        frames.append(im)
        if i % 30 == 0:
            print(f"quadro {i}/{n}")
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=int(1000 / fps), loop=0)
    mid = n // 2
    frames[mid].save(path.rsplit(".", 1)[0] + ".png")
    print(f"GIF salvo em {path} (+ PNG do quadro {mid})")


def export_png(path):
    snow, fire = Snow(), Fire()
    from PIL import Image
    for i in range(45):  # deixa fogo/neve entrarem no ritmo
        img = render(i / 15, 1 / 15, snow, fire)
    Image.fromarray(to_uint8(img)).resize((W * 5, H * 5), Image.NEAREST).save(path)
    print(f"PNG salvo em {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Sala de Natal animada em pixel art")
    ap.add_argument("--gif", help="grava um GIF (ex.: cena.gif)")
    ap.add_argument("--png", help="salva um quadro em PNG (ex.: cena.png)")
    ap.add_argument("--seconds", type=float, default=6.0)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--scale", type=int, default=6, help="escala da janela")
    ap.add_argument("--gif-scale", type=int, default=3)
    args = ap.parse_args()
    if args.gif:
        export_gif(args.gif, args.seconds, args.fps, args.gif_scale)
    elif args.png:
        export_png(args.png)
    else:
        run_window(args.scale)
