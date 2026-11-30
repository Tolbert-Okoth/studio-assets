import sys
from v3 import *
L_ = "/home/claude/new-repos/"
NFA = "Not financial advice."
SYN = "Demo on synthetic data. " + NFA

POSTS = {
"r01-intro": ("lift", [
  scene_hook("We test whether trading ideas are *real.*", "Osus Tech · quant research, Nairobi"),
  scene_text("What we do", "1. Check if a trading strategy or model survives *honest* testing.\n2. Publish the tools so you can run the tests *yourself.*"),
  scene_text("How we work", "Everything we publish is *open source.*\nIncluding the results that *failed.*"),
  scene_text("Who it is for", "Traders and prop-firm candidates who want their backtest checked.\nSmall funds and fintech teams that need research tooling."),
  scene_end("Follow along.", "One project at a time, three posts a week.", NFA)]),
"r02-nullsearch": ("drive", [
  scene_hook("Your backtest found an edge. Would *pure noise* find it too?", "Demo on synthetic data"),
  scene_text("The problem", "Any brute-force search produces a winner.\nThe real question: does the same search find one in data with *no edge?*"),
  scene_text("The test", img=L_+"backtest-null-search/docs/noise_hurdle.png", img_caption="", body="Run the search on real data and on noise with the same shape. Compare."),
  scene_text("The result", big="+2.16", body="A planted 3 bp/day edge scored IR *+2.16* against a noise line of +1.06.\nPure noise scored *−0.78.*"),
  scene_end("Save this.", "Tool: nullsearch, on our GitHub.", SYN)]),
"r03-costs": ("calm", [
  scene_hook("How much of your edge do *costs* really take?", "Demo on synthetic data"),
  scene_text("Net P&L hides the cost", "Statements show net results. You cannot see how much of the gross edge went to *spread and commission.*"),
  scene_text("The cost waterfall", img=L_+"trading-cost-audit/docs/cost_waterfall.png", img_caption="", body="costaudit splits gross edge into costs and net edge, from a plain trade ledger."),
  scene_text("The demo result", big="79%", body="Costs took *79%* of the gross edge.\nBreakeven cost: 0.48 price units. Actually paid: about 0.26."),
  scene_end("Save this.", "Tool: costaudit, on our GitHub.", SYN)]),
"r04-bar-vs-tick": ("drive", [
  scene_hook("A bar backtest turned a *losing* strategy into a *winner.*", "Demo on synthetic data"),
  scene_text("The setup", "We simulated a strategy with *no edge,* then tested it two ways: on ticks, and on bars."),
  scene_text("Ticks vs bars", img=L_+"dukascopy-tools/docs/bar_vs_tick.png", img_caption="", body="On ticks it loses *−0.47 R* per trade. A bar test that assumes the target is hit first shows *+0.12 R.*"),
  scene_text("The lesson", body="If your stop fits inside *one bar,* the bar backtest is guessing."),
  scene_end("Save this.", "Tool: dukafetch, on our GitHub.", SYN)]),
"r05-sizing": ("calm", [
  scene_hook("0.25% risk per trade? On a small account you are *not* taking it.", "Demo on synthetic data"),
  scene_text("Why", "Lots come in steps and have a minimum. So real risk *drifts* from intended risk."),
  scene_text("Transfer coefficient", big="0.03", body="1.00 means perfect. On a 1,000 account with floor rounding: *TC 0.03.*\nRisk taken: 145% of intended. 71% of trades forced to the minimum lot."),
  scene_text("The fix", img=L_+"small-account-sizing/docs/tc_by_capital.png", img_caption="", body="At 5,000: round to nearest with a hard risk cap. *TC 0.96,* risk taken 101%."),
  scene_end("Save this.", "Tool: lotsizing, on our GitHub.", SYN)]),
"r06-feeds": ("drive", [
  scene_hook("Same instrument, two vendors, *opposite* edges.", "Demo on synthetic data"),
  scene_text("The trap", "Noisy quotes fake *mean reversion.* Smoothed quotes fake *momentum.*"),
  scene_text("Three feeds, one true price", big="0.52 vs 2.80", body="Variance ratio VR(5). Clean feed: 0.97.\nNoisy feed *0.52.* Smoothed feed *2.80.*"),
  scene_text("Signature plot", img=L_+"market-microstructure-diagnostics/docs/signature_plot.png", img_caption="", body="Flat means a random walk. Rising at short intervals means noise."),
  scene_end("Save this.", "Tool: mmdiag, on our GitHub.", SYN)]),
"r07-gold": ("calm", [
  scene_hook("17 years of gold data. The regimes were *not* what the textbooks say.", "XAUUSD 5-minute data, 2009 to 2026"),
  scene_text("Exact structural breaks", img=L_+"gold-volatility-regimes/docs/breaks.png", img_caption="", body="Dated steps, not recurring states."),
  scene_text("What changed", big="59% → 49%", body="New York hours' share of gold's daily variance: *59%,* down to *49%* since late 2024."),
  scene_text("Our 3-regime model failed", "We set the pass rules before looking. Silhouette 0.20 vs 0.25 needed.\nVerdict: *not supported.* So we reported that."),
  scene_end("Save this.", "Repo: gold-volatility-regimes.", NFA)]),
"r08-propsim": ("drive", [
  scene_hook("A strategy with *zero edge* passes an FTMO-style 2-step about *29%* of the time.", "Demo on synthetic data"),
  scene_text("The simulator", "Monte Carlo on *17 real* prop-firm rulesets: drawdown floors, daily limits, consistency rules."),
  scene_text("Pass rate vs risk per trade", img=L_+"propfirm-pass-sim/docs/ftmo2_risk_curve.png", img_caption="", body="Zero edge passes about *29%* at 0.75 to 1% risk. Commonly reported real pass rates: around 10%."),
  scene_text("Sizing decides", "Too little risk times out: *60%* of zero-edge runs at 0.25%.\nDrawdown-aware sizing at 2% risk lifts a +0.10 R edge from *25% to 57%.*"),
  scene_end("Save this.", "Tool: propsim, on our GitHub.", SYN)]),
"r09-tpo": ("lift", [
  scene_hook("*+38%* in the backtest. Profit factor *1.01* out of sample.", "Market Profile engine · XAUUSD M5, 50,000 bars"),
  scene_text("The setup", "Causal TPO profiles, realistic spread and slippage, and a *5-fold purged* walk-forward test."),
  scene_text("An example profile", img="/home/claude/market-profile-vsa-engine/dalton_authentic_tpo_chart.png", img_caption=""),
  scene_text("Full sample vs out of sample", big="1.07 → 1.01", body="Profit factor fell from 1.07 to *1.01* out of sample.\nOnly *54.5%* of Monte Carlo paths ended profitable."),
  scene_end("No edge.", "We published it anyway. Repo: market-profile-vsa-engine.", NFA)]),
"r10-offer": ("lift", [
  scene_hook("Send us your backtest. We will tell you if it is *real.*"),
  scene_text("First 5 audits are free", "A *null test,* a *cost check* and a *look-ahead check* on one of your strategies or models.\nWe tell you what we find."),
  scene_end("DM AUDIT", "Send us the word AUDIT to start.", NFA)]),
}
if __name__ == "__main__":
    for n in (sys.argv[1:] or POSTS):
        mood, scenes = POSTS[n]; build(n, scenes, mood)
