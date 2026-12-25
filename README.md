# NQ VWAP band rejection
 
A pre-registered test of a VWAP deviation-band rejection rule on Nasdaq-100 futures (NQ), using 1-minute data.
 
**Result: no edge.** The rule lost 0.063R per trade on average after costs, over 21,357 trades from 2016 to 2023. None of the five hypotheses was supported. See [SUMMARY.md](SUMMARY.md).
 
## The question
 
Many traders use bands around VWAP as levels where price is likely to turn back. This project tests one exact version of that idea: when price touches a 1σ or 2σ band and is rejected, does trading back to VWAP make money?
 
## How it was tested
 
1. **The rule, hypotheses and pass conditions were written before any result was seen.** The `prereg-v1` tag marks that point.
2. **A power check came first.** It showed that each test could detect the smallest effect worth trading (0.15R), without showing any performance figure.
3. **The pass mark was raised for five hypotheses,** to |t| ≥ 2.58.
4. **The last three years were kept aside as a holdout,** only for hypotheses that passed. None did, so it was not used.
 
## Repository
 
| Path | Contents |
|---|---|
| `hypotheses/` | The five registered hypotheses |
| `src/data.py` | Loads and cleans the bars; adds VWAP and σ |
| `src/rule.py` | The trading rule and the random-entry control |
| `src/features.py` | ADX, value area, contract rolls and session windows |
| `src/stats.py` | Statistical tests and the verdict function |
| `scripts/` | The power check, self-tests and one script per hypothesis |
| `results/` | The power check output and a report for each hypothesis |
| `SUMMARY.md` | Results, limitations and conclusion |
 
## Data
 
The price data is not included because it belongs to the data provider. To run the code you need 1-minute NQ futures bars from London Strategic Edge.
 
Save them as `data/NASDAQ100_futures_1m_2016-11-27_2026-11-27.csv`, with these columns:
 
| Column | Meaning |
|---|---|
| `time` | Start of the bar, in UTC |
| `open`, `high`, `low`, `close` | Prices |
| `volume` | Contracts traded |
 
Data from another provider may give slightly different results, especially around contract rolls.
 
## Running it
 
You need Python 3 with `pandas` and `numpy`:
 
```
pip install pandas numpy
```
 
The self tests (don't need the data file):
 
```
python -m src.stats
python -m scripts.rule_selftest
python -m scripts.features_selftest
```
 
The power check and the five tests:
 
```
python -m scripts.power_check
python -m scripts.h1_baseline
python -m scripts.h2_control
python -m scripts.h3_adx
python -m scripts.h4_confluence
python -m scripts.h5_sessions
```
 
Each test saves a report in `results/`. It also saves its trade lists as CSV files, which are not tracked by git.

## Use of AI

The trading idea and the rule are my own: treating VWAP bands as rejection zones, the confirmation bar, the stops, the break-even rule and the target. So are the ideas of testing low ADX, value-area confluence and session opens.

I used Claude to draft part of the code. I went through the code function by function and made sure I understood it and that it made sense before moving on. I made the final design decisions and ran every test on the real data myself.
 
## Note
 
This is a research project, not financial advice.
