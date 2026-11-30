import sys, os
sys.path.insert(0, "/home/claude/ig")
import v5
from v5 import *
import v4
v4.OUTDIR = "v8"; os.makedirs("/home/claude/ig/v8", exist_ok=True)
T, NFA, SYN = v3.scene_text, "Not financial advice.", "Demo on synthetic data. Not financial advice."

HOL = {
"d24-killed": ("calm", [
  (scene_cold("YEAR IN FAILURES", "3 killed", "trading ideas we tested this year, then *threw away.*", "Published anyway, with the numbers"),
   "Three trading ideas we tested this year, then threw away."),
  (T("Market Profile engine", big="1.07 → 1.01", body="Profit factor: full sample vs *out of sample.*\nBreakeven after costs."),
   "One. A Market Profile engine on gold. Profit factor 1.07 in the full sample. 1.01 out of sample. Breakeven."),
  (T("Gold reversal signal", big="p = 0.62", body="Daily gold looked like a *random walk.*\nThe signal failed its pre-set gates."),
   "Two. A reversal signal on daily gold. The test said random walk, p equals 0.62. Killed."),
  (T("Gold 3-regime model", big="0.20 vs 0.25", body="Separation score vs the pass mark we *set in advance.*\nNot supported."),
   "Three. A three regime model for gold. It scored 0.20 against a pass mark of 0.25 that we set before looking. Killed."),
  (scene_end_dark("Killing a bad idea early saves *real money.*", FOLLOW, "Next: still open, free backtest audits.", NFA),
   "Killing a bad idea early saves real money. Save this, and follow. Next, our free backtest audits are still open."),
]),
"d27-audit": ("lift", [
  (scene_cold("FREE AUDIT", "FREE", "Still open: *backtest audits.*", "First 5 audits"),
   "Still open. Free backtest audits."),
  (T("What you get", "A *null test:* would pure noise find your edge too?\nA *cost check:* does it survive spread and fees?\nA *look-ahead check:* did it peek at the future?"),
   "You get three checks. A null test, would noise find your edge too. A cost check, does it survive spread and fees. And a look ahead check, did it peek at the future."),
  (T("How it works", "DM us the word *AUDIT.*\nSend one strategy or model.\nWe tell you exactly what we find."),
   "DM us the word audit, send one strategy or model, and we tell you exactly what we find."),
  (scene_end_dark("Find out before the market *tells you.*", "DM the word AUDIT.", "Next: one test to run before 2027.", NFA),
   "Find out before the market tells you. DM us the word audit. Next, one test to run before 2027."),
]),
"d30-noise-test": ("drive", [
  (scene_cold("BACKTEST TRAP", "1 test", "to run on your strategy *before 2027.*", "The noise test"),
   "One test to run on your strategy before 2027. The noise test."),
  (T("Step 1", "Run your usual strategy search on *real data.*\nNote the best result."),
   "Step one. Run your usual search on real data, and note the best result."),
  (T("Step 2", "Run the *exact same search* on price data with every direction *randomly flipped.*\nVolatility stays. Any real pattern is gone."),
   "Step two. Run the exact same search on price data with every direction randomly flipped. Volatility stays, any real pattern is gone."),
  (scene_bars("Step 3: compare (demo)", [("Pure noise", -0.78, lambda v: f"{v:+.2f}".replace("-", "−"), False),
                                         ("Noise line, the bar to beat", 1.06, lambda v: f"{v:+.2f}", False),
                                         ("Planted real edge", 2.16, lambda v: f"{v:+.2f}", True)], "Out-of-sample information ratio, synthetic data."),
   "Step three. Compare. In our demo, noise scored minus 0.78, the bar to beat was 1.06, and a real edge scored 2.16."),
  (scene_end_dark("If it can't beat noise, it's *luck.*", FOLLOW, "See you in January. More tests coming.",
                  "Free tool: nullsearch, on our GitHub. " + SYN),
   "If it can't beat noise, it's luck. Save this, and follow. See you in January."),
]),
}
if __name__ == "__main__":
    for n in (sys.argv[1:] or HOL):
        mood, pairs = HOL[n]
        build_voiced(n, [p[0] for p in pairs], [p[1] for p in pairs], mood)
