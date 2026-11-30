import sys, os
os.makedirs("/home/claude/ig/v4", exist_ok=True)
from v4 import *
import v3_posts  # scene layouts rebuilt below with the v4 BOTTOM
import importlib; importlib.reload(v3_posts)
from v3_posts import POSTS

NARR = {
"r01-intro": [
 "We test whether trading ideas are real.",
 "Osus Tech is a small quant research studio in Nairobi. We check if a trading strategy survives honest testing, then publish the tools so you can run the tests yourself.",
 "Everything we publish is open source. Including the results that failed.",
 "It's for traders and prop firm candidates who want their backtest checked, and for small funds that need research tools.",
 "Follow along, one project at a time."],
"r02-nullsearch": [
 "Your backtest found an edge. But would pure noise find it too?",
 "Any brute force search will give you a winner. The real question is whether the same search finds one in data with no edge at all.",
 "So run the search on real data, and on noise with the same shape. Then compare.",
 "In this demo, a planted edge scored plus 2.16, against a noise line of 1.06. Pure noise scored minus 0.78.",
 "If noise can match your result, you found luck. Save this. The tool is null search, on our GitHub."],
"r03-costs": [
 "How much of your edge do costs really take?",
 "Your statement shows net results. You never see how much went to spread and commission.",
 "Cost audit splits your gross edge into costs and net edge, from a plain trade ledger.",
 "In this demo, costs took 79 percent of the gross edge. Breakeven cost was 0.48. We were paying about 0.26.",
 "Know your breakeven before you scale. The tool is cost audit, on our GitHub."],
"r04-bar-vs-tick": [
 "A bar backtest turned a losing strategy into a winner.",
 "We simulated a strategy with no edge, then tested it two ways. On ticks, and on bars.",
 "On ticks, it loses 0.47 R per trade. The bar test, assuming the target gets hit first, shows plus 0.12 R.",
 "If your stop fits inside one bar, your backtest is guessing.",
 "Save this. The tool is duka fetch, on our GitHub."],
"r05-sizing": [
 "Risking 0.25 percent per trade? On a small account, you're not.",
 "Lots come in fixed steps with a minimum size. So your real risk drifts away from what you intended.",
 "On a 1,000 account, the transfer coefficient was 0.03, where 1 is perfect. Risk taken was 145 percent of intended.",
 "At 5,000, rounding to the nearest lot with a hard cap gets it to 0.96.",
 "Check your own sizing. The tool is lot sizing, on our GitHub."],
"r06-feeds": [
 "Same instrument, two data vendors, opposite edges.",
 "Noisy quotes fake mean reversion. Smoothed quotes fake momentum.",
 "The clean feed scored 0.97 on the variance ratio. The noisy feed, 0.52. The smoothed feed, 2.80.",
 "On a signature plot, flat means a random walk. Rising at short intervals means noise.",
 "If your edge changes with the feed, you're trading the feed. The tool is M M diag, on our GitHub."],
"r07-gold": [
 "Seventeen years of gold data. The regimes were not what the textbooks say.",
 "Exact structural breaks show dated steps, not repeating states.",
 "New York hours used to carry 59 percent of gold's daily variance. Since late 2024, it's 49.",
 "Our own three regime model failed the test we set before looking. So we reported that.",
 "Save this. The repo is gold volatility regimes."],
"r08-propsim": [
 "A strategy with zero edge passes an F T M O style two step about 29 percent of the time.",
 "We ran Monte Carlo on 17 real prop firm rulesets. Drawdown floors, daily limits, consistency rules.",
 "With no edge, at 0.75 to 1 percent risk, about 29 percent pass. Commonly reported real pass rates are around 10.",
 "Risk too little, and 60 percent time out. At 2 percent risk, drawdown aware sizing lifts a small edge from 25 to 57 percent.",
 "Sizing decides more than you think. The tool is prop sim, on our GitHub."],
"r09-tpo": [
 "Plus 38 percent in the backtest. Profit factor 1.01 out of sample.",
 "We built a Market Profile engine on gold, with realistic costs and a purged walk forward test.",
 "Here's one of its profiles.",
 "Profit factor fell from 1.07 to 1.01 out of sample. Only 54.5 percent of Monte Carlo paths ended profitable.",
 "No edge after costs. We published it anyway."],
"r10-offer": [
 "Send us your backtest. We'll tell you if it's real.",
 "The first five audits are free. A null test, a cost check, and a look ahead check, on one of your strategies.",
 "DM us the word audit to start."],
}
if __name__ == "__main__":
    for n in (sys.argv[1:] or POSTS):
        mood, scenes = POSTS[n]; build_voiced(n, scenes, NARR[n], mood)
