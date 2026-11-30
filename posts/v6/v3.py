"""Osus Tech Reel renderer v3: native 9:16, Instagram-safe layout, animated reveals, SFX, -14 LUFS."""
import numpy as np, subprocess, wave, os, sys, math
from PIL import Image, ImageDraw, ImageFont

F = "/usr/share/fonts/truetype/crosextra/"
def fb(s): return ImageFont.truetype(F + "Carlito-Bold.ttf", s)
def fr(s): return ImageFont.truetype(F + "Carlito-Regular.ttf", s)
BG = (246, 243, 236); INK = (25, 26, 23); RED = (165, 54, 68); MUT = (98, 95, 89)
W, H, FPS = 1080, 1920, 30
X0 = 70            # left margin
TXT_W = 860        # text column: stays clear of the right-hand button stack
TOP = 300          # below Instagram's top bar and our brand line
BOTTOM = 1430      # above the caption / username area
CHART_MAX_Y = 1120 # charts may go full width only above the button stack
OUT = "/home/claude/ig/v3"; os.makedirs(OUT, exist_ok=True)
SR = 44100

# ---------- text layout ----------
def tokens(text):
    out, on = [], False
    for w in text.split():
        start = w.startswith("*"); end = w.endswith("*") and (len(w) > 1 or not start)
        red = on or start
        out.append((w.replace("*", ""), red))
        if start and not (w.count("*") >= 2): on = True
        if end and not (start and w.count("*") >= 2): on = False
        if start and w.count("*") >= 2: on = False
    return out

def layout_words(text, size, bold, width):
    """Return lines -> list of (word, font, colour, x_offset)."""
    f_n = fb(size) if bold else fr(size); f_r = fb(size)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    sp = d.textlength(" ", font=f_n)
    lines, cur, x = [], [], 0
    for w, red in tokens(text):
        f = f_r if red else f_n
        wl = d.textlength(w, font=f)
        if cur and x + wl > width:
            lines.append(cur); cur, x = [], 0
        cur.append((w, f, RED if red else INK, x)); x += wl + sp
    if cur: lines.append(cur)
    return lines

def render_block(lines, lh, colour=None):
    h = lh * len(lines) + 20
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        for w, f, c, x in ln:
            d.text((x, i * lh), w, font=f, fill=colour or c)
    return im

# ---------- elements ----------
class El:
    def __init__(self, img, x, y, t_in, anim="fade_up", dur=0.3, hit=False):
        self.img, self.x, self.y, self.t_in, self.anim, self.dur, self.hit = img, x, y, t_in, anim, dur, hit
        self.cache = {}
    def state(self, t):
        p = min(1.0, max(0.0, (t - self.t_in) / self.dur))
        return 1 - (1 - p) ** 3  # ease-out
    def draw(self, canvas, t, dx=0):
        e = self.state(t)
        if e <= 0 and self.anim != "punch": return
        if self.anim == "punch" and t < self.t_in: e = 0.0
        k = round(e * 10)
        if k not in self.cache:
            im = self.img
            if self.anim in ("pop", "punch"):
                s = (1.25 if self.anim == "pop" else 1.18) - (0.25 if self.anim == "pop" else 0.18) * (k / 10)
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            if k < 10 and self.anim != "punch":
                a = im.getchannel("A").point(lambda v: int(v * k / 10)); im = im.copy(); im.putalpha(a)
            self.cache[k] = im
        im = self.cache[k]
        x, y = self.x, self.y
        if self.anim == "fade_up": y += int((1 - e) * 36)
        if self.anim == "punch":
            y -= (im.height - self.img.height) // 2
        elif self.anim == "pop":
            x -= (im.width - self.img.width) // 2; y -= (im.height - self.img.height) // 2
        if self.anim == "slide": x += int((1 - e) * 120)
        canvas.alpha_composite(im, (x + dx, y))

def words_of(text):
    return len(text.replace("*", "").split())

def center(els, top, bottom, limit=None):
    lo = min(e.y for e in els); hi = max(e.y + e.img.height for e in els)
    shift = max(0, ((bottom - top) - (hi - lo)) // 2 - (lo - top))
    if limit is not None: shift = min(shift, limit)
    for e in els: e.y += shift
    return els

# ---------- scenes ----------
def scene_hook(head, sub=None):
    els, y = [], TOP
    lines = layout_words(head, 106, True, TXT_W)
    t, hits = 0.15, []
    for ln in lines:
        for w, f, c, xo in ln:
            im = Image.new("RGBA", (int(f.getlength(w)) + 10, 135), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), w, font=f, fill=c)
            red = c == RED
            els.append(El(im, X0 + int(xo), y, t, "pop" if red else "fade_up", 0.22 if red else 0.18, hit=red))
            t += 0.11
        y += 122
    if sub:
        im = render_block(layout_words(sub, 48, False, TXT_W), 60, RED)
        els.append(El(im, X0, y + 40, t + 0.2))
    dur = max(2.6, t + words_of(head) / 4.5 + 0.8)
    return center(els, TOP, BOTTOM - 120), dur

def scene_text(head, body=None, big=None, img=None, img_caption=None):
    els, y, t = [], TOP, 0.05
    hl = layout_words(head, 74, True, TXT_W)
    els.append(El(render_block(hl, 88), X0, y, t)); y += 88 * len(hl) + 34; t += 0.35
    if big:
        f = fb(150); im = Image.new("RGBA", (int(f.getlength(big)) + 20, 180), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), big, font=f, fill=RED)
        els.append(El(im, X0, y, t, "pop", 0.25, hit=True)); y += 190; t += 0.5
    if img:
        ch = Image.open(img).convert("RGBA"); cw = W - 80
        ch = ch.resize((cw, int(ch.height * cw / ch.width)), Image.LANCZOS)
        maxh = CHART_MAX_Y - y
        if ch.height > maxh:
            s = maxh / ch.height; ch = ch.resize((int(ch.width * s), maxh), Image.LANCZOS)
        card = Image.new("RGBA", (ch.width + 16, ch.height + 16), (255, 255, 255, 255)); card.alpha_composite(ch, (8, 8))
        els.append(El(card, (W - card.width) // 2, y, t, "slide", 0.35)); y += card.height + 30; t += 0.6
    nwords = words_of(head) + (words_of(img_caption or "") if img else 0)
    paras = [p for p in (body or "").split("\n") if p]
    size = 54
    while True:  # shrink body until it fits above the caption area
        blocks = [layout_words(p, size, False, TXT_W) for p in paras]
        need = sum(size * 1.27 * len(b) + 26 for b in blocks)
        if y + need <= BOTTOM or size <= 40: break
        size -= 2
    lh = int(size * 1.27)
    for p, b in zip(paras, blocks):
        els.append(El(render_block(b, lh), X0, y, t)); y += lh * len(b) + 26
        t += 0.25 + words_of(p) / 5.0; nwords += words_of(p)
    assert y <= BOTTOM + 30, (head, y)
    chart_bottom = max([e.y + e.img.height for e in els if e.anim == 'slide'] or [0])
    center(els, TOP, BOTTOM, None if not chart_bottom else max(0, CHART_MAX_Y + 40 - chart_bottom))
    dur = min(9.0, max(3.0, 1.0 + nwords / 3.3 + (2.5 if img else 0)))
    return els, dur

def scene_end(line1, line2, small=None):
    els, y = [], TOP
    sz = 120
    while fb(sz).getlength(line1) > TXT_W and sz > 70: sz -= 4
    f = fb(sz); im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), line1, font=f, fill=RED)
    els.append(El(im, X0, y, 0.05, "pop", 0.25, hit=True)); y += 170
    b = layout_words(line2, 56, True, TXT_W); els.append(El(render_block(b, 70), X0, y, 0.4)); y += 70 * len(b) + 40
    if small:
        b = layout_words(small, 38, False, TXT_W); els.append(El(render_block(b, 48, MUT), X0, y, 0.7))
    return center(els, TOP, BOTTOM - 120), 3.6

# ---------- frame chrome ----------
def chrome():
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=RED)
    d.text((X0, 218), "OSUS TECH", font=fb(34), fill=RED)
    d.text((X0 + fb(34).getlength("OSUS TECH") + 16, 218), "@_osustech12", font=fr(34), fill=MUT)
    return im
CHROME = chrome()

# ---------- audio ----------
def tone(f, n, a): return np.sin(2 * np.pi * f * np.arange(n) / SR) * a
def music(T, mood, energy_at):
    n = int(T * SR); L = np.zeros(n); R = np.zeros(n)
    roots = {"calm": [57, 53, 48, 55], "drive": [52, 48, 55, 50], "lift": [50, 55, 52, 48]}[mood]
    bpm = 120; beat = 60 / bpm; bar = beat * 4
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    rng = np.random.default_rng(len(mood))
    for b in range(int(T / bar) + 1):
        r = roots[b % 4]; s = int(b * bar * SR); e = min(n, int((b + 1) * bar * SR))
        if s >= n: break
        tt = np.arange(e - s) / SR; env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar - tt) / 0.4)
        for iv, pan in ((0, .5), (3, .3), (7, .7), (12, .5)):
            f = mf(r + iv)
            sig = env * (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*(f*1.003)*tt)) * 0.05
            L[s:e] += sig * (1 - pan); R[s:e] += sig * pan
        bass = env * np.sin(2 * np.pi * mf(r - 12) * tt) * 0.16; L[s:e] += bass; R[s:e] += bass
        # arpeggio pluck on 8ths once energy starts
        for k in range(8):
            ts = b * bar + k * beat / 2
            if ts < energy_at or ts >= T: continue
            m = r + [0, 7, 12, 15, 19, 15, 12, 7][k]; ln = int(0.35 * SR); st = int(ts * SR)
            pl = tone(mf(m), ln, 0.07) * np.exp(-np.arange(ln) / SR * 9)
            ee = min(n, st + ln); pan = 0.3 if k % 2 else 0.7
            L[st:ee] += pl[:ee - st] * (1 - pan); R[st:ee] += pl[:ee - st] * pan
    for k in range(int(T / beat)):  # kick on beats, hat on offbeats
        st = int(k * beat * SR); ln = int(0.22 * SR); ee = min(n, st + ln); tt = np.arange(ee - st) / SR
        kick = np.sin(2*np.pi*(55 + 70*np.exp(-tt*30))*tt) * np.exp(-tt*16) * (0.30 if k*beat >= energy_at else 0.16)
        L[st:ee] += kick; R[st:ee] += kick
        st2 = int((k * beat + beat / 2) * SR); ln2 = int(0.05 * SR); ee2 = min(n, st2 + ln2)
        if st2 < n:
            hat = rng.standard_normal(ee2 - st2) * np.exp(-np.arange(ee2 - st2) / SR * 80) * 0.035
            L[st2:ee2] += hat * 0.8; R[st2:ee2] += hat
    fade = np.minimum(1, np.arange(n) / SR / 0.6) * np.minimum(1, (T - np.arange(n) / SR) / 0.8)
    return L * fade, R * fade

def whoosh(L, R, t):
    ln = int(0.35 * SR); st = max(0, int((t - 0.2) * SR)); ee = min(len(L), st + ln)
    x = np.random.default_rng(int(t * 100)).standard_normal(ee - st)
    env = np.sin(np.linspace(0, np.pi, ee - st)) ** 2
    y = np.convolve(x, np.ones(6) / 6, "same") * env * 0.22
    L[st:ee] += y * np.linspace(0.3, 1, ee - st); R[st:ee] += y * np.linspace(1, 0.3, ee - st)

def hit(L, R, t):
    ln = int(0.4 * SR); st = int(t * SR); ee = min(len(L), st + ln); tt = np.arange(ee - st) / SR
    y = np.sin(2*np.pi*(80 + 120*np.exp(-tt*40))*tt) * np.exp(-tt*9) * 0.35 + np.sin(2*np.pi*1760*tt) * np.exp(-tt*30) * 0.06
    L[st:ee] += y; R[st:ee] += y

# ---------- build ----------
TR = 0.3  # transition seconds
def build(name, scenes, mood="calm"):
    built = [s for s in scenes]
    starts, t = [], 0.0
    for els, d in built:
        starts.append(t); t += d
    T = t
    # audio
    L, R = music(T, mood, energy_at=starts[1] if len(starts) > 1 else 0)
    for i, (els, d) in enumerate(built):
        if i > 0: whoosh(L, R, starts[i])
        for e in els:
            if e.hit: hit(L, R, starts[i] + e.t_in + 0.05)
    st = np.stack([L, R], 1); st /= np.abs(st).max() * 1.05
    wav = f"/tmp/{name}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    # video
    mp4 = f"{OUT}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]", "-map", "0:v", "-map", "[a]",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", mp4], stdin=subprocess.PIPE)
    def scene_frame(i, lt, dx=0, base=None):
        c = base if base is not None else Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in built[i][0]: e.draw(c, lt, dx)
        return c
    nf = int(T * FPS)
    for f in range(nf):
        tt = f / FPS
        i = max(k for k in range(len(starts)) if starts[k] <= tt)
        lt = tt - starts[i]
        frame = CHROME.copy()
        if i > 0 and lt < TR:
            e = 1 - (1 - lt / TR) ** 3
            prev = scene_frame(i - 1, 99)
            frame.alpha_composite(prev, (-int(e * W), 0))
            cur = scene_frame(i, lt); frame.alpha_composite(cur, (W - int(e * W), 0))
        else:
            scene_frame(i, lt, base=frame)
        p.stdin.write(frame.convert("RGB").tobytes())
        if f == nf - 1: pass
    p.stdin.close(); p.wait()
    # cover = hook fully revealed
    cov = CHROME.copy(); scene_frame(0, 99, base=cov); cov.convert("RGB").save(f"{OUT}/{name}-cover.jpg", quality=92)
    print(name, round(T, 1), "s")
