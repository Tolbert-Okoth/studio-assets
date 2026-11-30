"""v5: editorial revision. Series tags, animated brand bar charts, tighter scripts, faster voice."""
import sys, os
sys.path.insert(0, "/home/claude/ig")
import v4
v4.OUTDIR = "v6"; v4.SPEED = 1.08
os.makedirs("/home/claude/ig/v6", exist_ok=True)
from v4 import *
import v3

GREY = (190, 186, 178)
def scene_hook_tag(tag, head, sub=None):
    els, d = v3.scene_hook(head, sub)
    f = fb(34); w = int(f.getlength(tag)) + 36
    im = Image.new("RGBA", (w, 56), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, 55), radius=28, fill=RED); dd.text((18, 9), tag, font=f, fill=(255, 255, 255))
    top = min(e.y for e in els)
    els.insert(0, El(im, X0, top - 90, 0.0, "fade_up", 0.2))
    return els, d

class BarEl(El):
    def __init__(self, label, value, fmt, colour, x_zero, scale, y, t_in, hit=False):
        super().__init__(Image.new("RGBA", (10, 150), (0, 0, 0, 0)), X0, y, t_in, "bar", 0.7, hit)
        self.label, self.value, self.fmt, self.colour, self.x_zero, self.scale = label, value, fmt, colour, x_zero, scale
        self.axis = False
    def draw(self, canvas, t, dx=0):
        e = self.state(t)
        if e <= 0: return
        d = ImageDraw.Draw(canvas); y = self.y
        d.text((X0 + dx, y), self.label, font=fb(48), fill=INK)
        v = self.value * e; L = int(abs(v) * self.scale)
        x0 = self.x_zero + dx; by = y + 66
        if v >= 0: d.rectangle((x0, by, x0 + L, by + 84), fill=self.colour)
        else: d.rectangle((x0 - L, by, x0, by + 84), fill=self.colour)
        if self.axis: d.rectangle((x0 - 2, by - 8, x0 + 2, by + 92), fill=INK)
        txt = self.fmt(v); f = fb(62)
        tw = f.getlength(txt)
        tx = x0 + L + 16 if v >= 0 else x0 - L - 16 - tw
        d.text((tx, by + 4), txt, font=f, fill=RED if self.colour == RED else INK)

def scene_bars(head, bars, note=None):
    """bars: (label, value, fmt, red?)"""
    els, y = [], v3.TOP
    hl = v3.layout_words(head, 74, True, TXT_W)
    els.append(El(v3.render_block(hl, 88), X0, y, 0.05)); y += 88 * len(hl) + 40
    neg = max([-b[1] for b in bars if b[1] < 0] or [0]); pos = max([b[1] for b in bars if b[1] > 0] or [0])
    margin = 230
    inner = TXT_W - (2 * margin if neg else margin)
    scale = inner / (neg + pos)
    x_zero = X0 + (margin if neg else 0) + int(neg * scale)
    t = 0.5
    for label, val, fmt, red in bars:
        b = BarEl(label, val, fmt, RED if red else GREY, x_zero, scale, y, t, hit=red); b.axis = bool(neg)
        b.img = Image.new("RGBA", (10, 175), (0, 0, 0, 0)); els.append(b); y += 190; t += 0.6
    if note:
        b = v3.layout_words(note, 44, False, TXT_W)
        els.append(El(v3.render_block(b, 56, MUT), X0, y + 10, t + 0.3)); y += 56 * len(b) + 10
    assert y <= v3.BOTTOM + 30, (head, y)
    return v3.center(els, v3.TOP, v3.BOTTOM), 4.0

T, E = v3.scene_text, v3.scene_end
pct = lambda v: f"{v:.0f}%"
NFA = "Not financial advice."; SYN = "Demo on synthetic data. " + NFA

POSTS = {
"d01-propsim": ("drive", [
  (scene_hook_tag("PROP FIRM MATH", "Zero edge. *29%* pass rate.", "FTMO-style 2-step, simulated on synthetic data"),
   "A strategy with zero edge passes an F T M O style challenge 29 percent of the time."),
  (scene_bars("Pass rate with zero edge", [("Zero edge, 0.75 to 1% risk", 29, pct, True), ("Commonly reported real pass rate", 10, lambda v: f"~{v:.0f}%", False)],
              "Simulation across 17 real prop-firm rulesets."),
   "With no edge at all, at 0.75 to 1 percent risk, about 29 percent pass. Real pass rates are commonly reported around 10."),
  (scene_bars("Same small edge, 2% risk", [("Fixed sizing", 25, pct, False), ("Drawdown-aware sizing", 57, pct, True)],
              "Cutting risk as the drawdown floor gets close."),
   "Now add a small edge at 2 percent risk. Fixed sizing passes 25 percent. Cutting risk near the drawdown floor lifts it to 57."),
  (T("Too little risk fails too", big="60%", body="of zero-edge runs at 0.25% risk *time out* before the target."),
   "Risk too little, and 60 percent of runs time out."),
  (E("Save this.", "Tool: propsim, free on our GitHub.", SYN),
   "Save this before your next challenge. Prop sim is free on our GitHub.")]),
"d03-intro": ("lift", [
  (scene_hook_tag("WHO WE ARE", "We test whether trading ideas are *real.*", "Osus Tech · quant research, Nairobi"),
   "We test whether trading ideas are real."),
  (T("What we do", "We check if a strategy survives *honest* testing.\nThen we publish the tools, free, so you can test *yours.*"),
   "We check whether a trading strategy survives honest testing. Then we publish the tools, free, so you can test yours."),
  (T("We publish the failures too", "One engine made *+38%* in its backtest.\nOut of sample: profit factor *1.01.* We posted it anyway."),
   "Including the failures. One engine made 38 percent in its backtest, and almost nothing out of sample. We published it anyway."),
  (E("Follow along.", "Prop-firm math, backtest traps and gold data. Three posts a week.", NFA),
   "Follow for prop firm math, backtest traps, and gold data. Three posts a week.")]),
"d05-bar-vs-tick": ("drive", [
  (scene_hook_tag("BACKTEST TRAP", "Your bar backtest can turn a *loser* into a *winner.*", "Simulated on synthetic data"),
   "Your bar backtest can turn a losing strategy into a winner."),
  (scene_bars("Same strategy, two tests", [("Tick test (the truth)", -0.47, lambda v: f"{v:+.2f} R".replace("-", "−"), True),
                                           ("Bar test, target-first", 0.12, lambda v: f"{v:+.2f} R", False)], "R per trade. The strategy has no edge."),
   "We simulated a strategy with no edge. Tested on ticks, it loses 0.47 R per trade. Tested on bars, assuming the target hits first, it shows plus 0.12."),
  (T("Why it happens", "When your stop and target both fit inside *one bar,* the bar can't tell which was hit first.\nSo the backtest *guesses.*"),
   "When your stop and target both fit inside one bar, the bar can't tell which was hit first. So the backtest guesses."),
  (E("Test on ticks.", "Tool: dukafetch, free on our GitHub.", SYN),
   "Test tight stops on tick data. The tool is duka fetch, free on our GitHub.")]),
"d08-costs": ("calm", [
  (scene_hook_tag("BACKTEST TRAP", "Costs took *79%* of this strategy's edge.", "Demo on synthetic data"),
   "Costs took 79 percent of this strategy's edge."),
  (scene_bars("Where the edge went", [("Gross edge", 100, pct, False), ("Spread, commission, swap", 79, pct, True), ("Left for you", 21, pct, False)]),
   "Your statement only shows net profit. Split it open, and spread, commission and swap took 79 percent. You keep 21."),
  (T("Your breakeven cost", big="0.48", body="Above this cost per round trip, the strategy loses.\nThis demo paid about *0.26.*"),
   "The breakeven cost here was 0.48 per trade. We paid about 0.26. A worse broker or session can cross that line."),
  (E("Know your breakeven.", "Tool: costaudit, free on our GitHub.", SYN),
   "Know your breakeven before you scale. The tool is cost audit, free on our GitHub.")]),
"d10-sizing": ("calm", [
  (scene_hook_tag("RISK MATH", "Risking 0.25% on a small account? You're *not.*", "Demo on synthetic data"),
   "Risking 0.25 percent per trade on a small account? You're not."),
  (scene_bars("1,000 account, lots rounded down", [("Risk you planned", 100, pct, False), ("Risk you took", 145, pct, True)]),
   "Lots come in fixed steps with a minimum size. On a 1,000 account, the risk actually taken was 145 percent of plan."),
  (T("Why", big="71%", body="of trades were forced up to the *minimum lot.*"),
   "71 percent of trades were forced up to the minimum lot."),
  (T("The fix", "At 5,000: round to the nearest lot with a *hard risk cap.*\nRisk taken: *101%* of plan."),
   "On 5,000, rounding to the nearest lot with a hard cap gets you to 101 percent."),
  (E("Check your sizing.", "Tool: lotsizing, free on our GitHub.", SYN),
   "Check your own sizing. The tool is lot sizing, free on our GitHub.")]),
"d12-gold": ("calm", [
  (scene_hook_tag("GOLD DATA", "Gold's New York session isn't what it *used to be.*", "XAUUSD 5-minute data, 2009 to 2026"),
   "Gold's New York session isn't what it used to be."),
  (scene_bars("NY hours' share of gold's daily variance", [("Before late 2024", 59, pct, False), ("Since late 2024", 49, pct, True)]),
   "New York hours used to carry 59 percent of gold's daily variance. Since late 2024, it's 49."),
  (T("Gold changes at dates", "Volatility stepped up in *Feb 2017, Jun 2019 and Apr 2025.*\nSince late 2022, 5-minute mean reversion faded to about *zero.*"),
   "Volatility stepped up at clear dates. And since late 2022, five minute mean reversion has faded to about zero."),
  (T("Our own model failed", "We set the pass rules before looking. Our 3-regime model *failed* them.\nSo we reported that."),
   "Our own three regime model failed its pre-set test. We reported it."),
  (E("Save this.", "Repo: gold-volatility-regimes.", NFA),
   "The repo is gold volatility regimes.")]),
"d15-nullsearch": ("drive", [
  (scene_hook_tag("BACKTEST TRAP", "Would *pure noise* find your edge too?", "Demo on synthetic data"),
   "Your backtest found an edge. Would pure noise find it too?"),
  (T("Any search finds a winner", "Try enough settings and something always looks good.\nSo run the same search on data with *no edge.*"),
   "Try enough settings and something always looks good. So run the exact same search on data with no edge."),
  (scene_bars("Out-of-sample score", [("Pure noise", -0.78, lambda v: f"{v:+.2f}".replace("-", "−"), False),
                                      ("Noise line, the bar to beat", 1.06, lambda v: f"{v:+.2f}", False),
                                      ("Planted real edge", 2.16, lambda v: f"{v:+.2f}", True)], "Information ratio, walk-forward."),
   "In this demo, pure noise scored minus 0.78. The bar to beat was 1.06. A real planted edge scored 2.16. Detected."),
  (E("Beat the noise.", "Tool: nullsearch, free on our GitHub.", SYN),
   "If your result can't beat noise, it's luck. The tool is null search, free on our GitHub.")]),
"d17-feeds": ("drive", [
  (scene_hook_tag("DATA TRAP", "Same market, two data feeds, *opposite* edges.", "Demo on synthetic data"),
   "Same market, two data feeds, opposite edges."),
  (T("The trap", "Noisy quotes fake *mean reversion.*\nSmoothed quotes fake *momentum.*"),
   "Noisy quotes make prices look mean reverting. Smoothed quotes make them look like they trend."),
  (scene_bars("Variance ratio, same true price", [("Noisy feed", 0.52, lambda v: f"{v:.2f}", True), ("Clean feed", 0.97, lambda v: f"{v:.2f}", False),
                                                  ("Smoothed feed", 2.80, lambda v: f"{v:.2f}", True)], "1.00 means a random walk."),
   "Same true price. The clean feed scores 0.97, close to random. The noisy feed, 0.52. The smoothed feed, 2.80."),
  (E("Test the feed first.", "Tool: mmdiag, free on our GitHub.", SYN),
   "If your edge changes with the feed, you're trading the feed. The tool is M M diag, free on our GitHub.")]),
"d19-tpo": ("lift", [
  (scene_hook_tag("NEGATIVE RESULT", "*+38%* in the backtest. *No edge* out of sample.", "Market Profile engine · gold M5, 50,000 bars"),
   "Plus 38 percent in the backtest. No edge out of sample."),
  (T("Built properly", "Causal TPO profiles, realistic costs, and a *5-fold purged* walk-forward test."),
   "We built a Market Profile engine on gold, with realistic costs and a purged walk forward test."),
  (T("Profit factor", big="1.07 → 1.01", body="Only *54.5%* of Monte Carlo paths ended profitable.\nBarely better than a coin flip."),
   "Profit factor fell from 1.07 to 1.01. Only 54.5 percent of simulated paths ended profitable. Barely better than a coin flip."),
  (E("We posted it anyway.", "Negative results are results. Repo: market-profile-vsa-engine.", NFA),
   "We published it anyway. Negative results are still results.")]),
"d22-offer": ("lift", [
  (scene_hook_tag("FREE AUDIT", "Send us your backtest. We'll tell you if it's *real.*"),
   "Send us your backtest. We'll tell you if it's real."),
  (T("First 5 audits are free", "A *null test,* a *cost check* and a *look-ahead check* on one of your strategies.\nWe tell you exactly what we find."),
   "The first five audits are free. A null test, a cost check, and a look ahead check on one of your strategies. We tell you exactly what we find."),
  (E("DM AUDIT", "Send us the word AUDIT to start.", NFA),
   "DM us the word audit to start.")]),
}

LRED = (226, 92, 108)
def scene_cold(tag, stat, line, sub=None):
    """Frame-one hook: full-bleed ink, giant number punches in, everything readable at t=0."""
    els = []
    bg = Image.new("RGBA", (W, H), INK + (255,)); d = ImageDraw.Draw(bg)
    d.rectangle([0, 0, W, 10], fill=LRED)
    d.text((X0, 218), "OSUS TECH", font=fb(34), fill=LRED)
    d.text((X0 + fb(34).getlength("OSUS TECH") + 16, 218), "@_osustech12", font=fr(34), fill=(170, 166, 158))
    els.append(El(bg, 0, 0, -1, "fade", 0.01))
    f = fb(34); w = int(f.getlength(tag)) + 36
    pill = Image.new("RGBA", (w, 56), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, w - 1, 55), radius=28, fill=LRED); pd.text((18, 9), tag, font=f, fill=(255, 255, 255))
    y = 540
    els.append(El(pill, X0, y, -1, "fade", 0.01)); y += 100
    sz = 270
    while fb(sz).getlength(stat) * 1.18 > TXT_W + 40 and sz > 110: sz -= 6
    st = Image.new("RGBA", (int(fb(sz).getlength(stat)) + 20, int(sz * 1.2)), (0, 0, 0, 0))
    ImageDraw.Draw(st).text((0, 0), stat, font=fb(sz), fill=LRED)
    els.append(El(st, X0, y, 0.0, "punch", 0.35, hit=True)); y += int(sz * 1.15) + 10
    lines = v3.layout_words(line, 78, True, TXT_W)
    im = Image.new("RGBA", (W, 92 * len(lines) + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        for wd, fnt, c, xo in ln: dd.text((xo, i * 92), wd, font=fnt, fill=LRED if c == RED else (246, 243, 236))
    els.append(El(im, X0, y, -1, "fade", 0.01)); y += 92 * len(lines) + 20
    if sub:
        b = v3.layout_words(sub, 42, False, TXT_W)
        els.append(El(v3.render_block(b, 52, (170, 166, 158)), X0, y + 10, -1, "fade", 0.01))
    return els, 2.2

COLD = {
 "d01-propsim": (("PROP FIRM MATH", "29%", "pass rate with *zero edge.*", "FTMO-style 2-step, simulated on synthetic data"),
                 "A strategy with zero edge passes an F T M O style challenge 29 percent of the time. Here's what decides it."),
 "d03-intro": (("WHO WE ARE", "Real or luck?", "We test trading ideas, and publish the *failures.*", "Osus Tech · quant research, Nairobi"),
               "Is your trading edge real, or luck? That's what we test."),
 "d05-bar-vs-tick": (("BACKTEST TRAP", "+0.12 R", "A losing strategy. Your bar backtest says it *wins.*", "Simulated on synthetic data"),
                     "This strategy loses money. Your bar backtest says it wins."),
 "d08-costs": (("BACKTEST TRAP", "79%", "of this strategy's edge went to *costs.*", "Demo on synthetic data"),
               "79 percent of this strategy's edge went to costs. Here's where."),
 "d10-sizing": (("RISK MATH", "145%", "of planned risk, taken on a *small account.*", "Demo on synthetic data"),
                "You planned 0.25 percent risk. On a small account, you took 145 percent of that."),
 "d12-gold": (("GOLD DATA", "59% → 49%", "Gold's New York session *changed.*", "XAUUSD 5-minute data, 2009 to 2026"),
              "Gold's New York session isn't what it used to be."),
 "d15-nullsearch": (("BACKTEST TRAP", "Edge or noise?", "Pure noise can pass your backtest *too.*", "Demo on synthetic data"),
                    "Pure noise can pass your backtest too. Here's how to check."),
 "d17-feeds": (("DATA TRAP", "0.52 vs 2.80", "Same market. Two feeds. *Opposite* edges.", "Demo on synthetic data"),
               "Same market, two data feeds, opposite edges."),
 "d19-tpo": (("NEGATIVE RESULT", "+38%", "in the backtest. *No edge* out of sample.", "Market Profile engine · gold M5, 50,000 bars"),
             "Plus 38 percent in the backtest. No edge out of sample."),
 "d22-offer": (("FREE AUDIT", "FREE", "We'll tell you if your backtest is *real.*", "First 5 audits"),
               "Send us your backtest. We'll tell you if it's real. Free."),
}
for k, (args, narr) in COLD.items():
    mood, pairs = POSTS[k]
    pairs[0] = (scene_cold(*args), narr)

if __name__ == "__main__":
    for n in (sys.argv[1:] or POSTS):
        mood, pairs = POSTS[n]
        build_voiced(n, [p[0] for p in pairs], [p[1] for p in pairs], mood)
