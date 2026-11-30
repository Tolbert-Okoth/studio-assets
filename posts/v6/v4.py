"""v4: v3 visuals + Kokoro voiceover (af_heart), music ducked under voice, phrase captions synced to speech."""
import sys, numpy as np, wave, subprocess
sys.path.insert(0, "/home/claude/ig")
import v3
v3.BOTTOM = 1210                     # leave room for the caption pill
v3.CHART_MAX_Y = 990
from v3 import *
from kokoro_onnx import Kokoro
KO = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
VOICE = "af_heart"
OUTDIR = "v4"
SPEED = 1.0
CAP_Y = 1262

def speak(text):
    s, sr = KO.create(text, voice=VOICE, speed=SPEED, lang="en-us")
    if sr != SR:
        idx = np.linspace(0, len(s) - 1, int(len(s) * SR / sr)); s = np.interp(idx, np.arange(len(s)), s)
    return s.astype(np.float64)

import re
DISPLAY = [("F T M O", "FTMO"), ("M M diag", "mmdiag"), ("null search", "nullsearch"), ("Cost audit", "costaudit"),
           ("cost audit", "costaudit"), ("duka fetch", "dukafetch"), ("lot sizing, on", "lotsizing, on"), ("prop sim", "propsim"),
           ("gold volatility regimes", "gold-volatility-regimes"), ("Seventeen", "17"), ("two step", "2-step"),
           ("three regime", "3-regime"), ("prop firm", "prop-firm"), ("brute force", "brute-force"), ("look ahead", "look-ahead"),
           ("walk forward", "walk-forward"), ("drawdown aware", "drawdown-aware"), ("five audits", "5 audits"), ("word audit", "word AUDIT"), ("five minute", "5-minute"), ("mean reverting", "mean-reverting")]
def display(text):
    for a, b in DISPLAY: text = text.replace(a, b)
    text = re.sub(r"(\d) percent", r"\1%", text)
    text = re.sub(r"\bplus (\d)", r"+\1", text); text = re.sub(r"\bminus (\d)", r"−\1", text)
    return text

def phrases(text, maxw=4):
    text = display(text)
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= maxw or w[-1] in ".,?!;:":
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out

def cap_img(txt):
    f = fb(54); d = ImageDraw.Draw(Image.new("RGB", (5, 5)))
    while d.textlength(txt, font=f) > TXT_W - 40 and f.size > 40: f = fb(f.size - 2)
    w = int(d.textlength(txt, font=f)) + 44
    im = Image.new("RGBA", (w, 84), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, 83), radius=18, fill=INK + (240,), outline=(255, 255, 255), width=3)
    dd.text((22, 12), txt, font=f, fill=(255, 255, 255))
    return im

class Cap(El):
    def __init__(self, img, x, y, t_in, t_out):
        super().__init__(img, x, y, t_in, "fade", 0.06); self.t_out = t_out
    def draw(self, canvas, t, dx=0):
        if t >= self.t_out: return
        super().draw(canvas, t, dx)

def build_voiced(name, scenes, narr, mood):
    assert len(scenes) == len(narr), name
    VO, LEADS = [], []
    new = []
    for si, ((els, d), text) in enumerate(zip(scenes, narr)):
        LEAD = 0.05 if si == 0 else 0.2; LEADS.append(LEAD)
        v = speak(text); VO.append(v)
        vd = len(v) / SR
        last = max(e.t_in + e.dur for e in els)
        d2 = max(vd + LEAD + 0.55, last + 0.8, 2.5)
        # captions: phrases timed by character share of the spoken segment
        ph = phrases(text); tot = sum(len(p) for p in ph); t = LEAD
        caps = []
        for p in ph:
            dur = vd * len(p) / tot
            im = cap_img(p.replace(" ,", ","))
            caps.append(Cap(im, (W - im.width) // 2 - 45, CAP_Y, t, t + dur)); t += dur
        new.append((els + caps, d2))
    starts, t = [], 0.0
    for _, d in new: starts.append(t); t += d
    T = t
    L, R = music(T, mood, energy_at=starts[1] if len(starts) > 1 else 0)
    for i, (els, d) in enumerate(new):
        if i > 0: whoosh(L, R, starts[i])
        for e in els:
            if e.hit: hit(L, R, starts[i] + e.t_in + 0.05)
    bed = np.stack([L, R], 1); bed /= np.abs(bed).max()
    vo = np.zeros(len(bed))
    for s0, v, ld in zip(starts, VO, LEADS):
        a = int((s0 + ld) * SR); b = min(len(vo), a + len(v)); vo[a:b] += v[:b - a]
    vo /= np.abs(vo).max()
    # duck: music at 0.16 under voice, 0.30 in gaps (smoothed envelope)
    env = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    gain = 0.30 - 0.14 * np.clip(env * 3, 0, 1)
    mix = bed * gain[:, None] + vo[:, None] * 0.9
    mix /= np.abs(mix).max() * 1.02
    wav = f"/tmp/{name}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    mp4 = f"/home/claude/ig/{OUTDIR}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]", "-map", "0:v", "-map", "[a]",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", mp4], stdin=subprocess.PIPE)
    def sf(i, lt, base=None):
        c = base if base is not None else Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in new[i][0]: e.draw(c, lt)
        return c
    for f in range(int(T * FPS)):
        tt = f / FPS; i = max(k for k in range(len(starts)) if starts[k] <= tt); lt = tt - starts[i]
        fr_ = CHROME.copy()
        if i > 0 and lt < TR:
            e = 1 - (1 - lt / TR) ** 3
            fr_.alpha_composite(sf(i - 1, new[i - 1][1] - 0.01), (-int(e * W), 0))
            fr_.alpha_composite(sf(i, lt), (W - int(e * W), 0))
        else:
            sf(i, lt, base=fr_)
        p.stdin.write(fr_.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    cov = CHROME.copy()
    for e in new[0][0]:
        if not isinstance(e, Cap): e.draw(cov, 99)
    cov.convert("RGB").save(f"/home/claude/ig/{OUTDIR}/{name}-cover.jpg", quality=92)
    print(name, round(T, 1), "s")
