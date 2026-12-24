# NBA Oracle

A Python research project for replaying NBA moneyline decisions. I built it to answer a question about each forecast. Given only the information available before tipoff, would the model act, flag the game for review or pass?

## Replay 12 games offline

[View the frozen inputs](data/fixtures/phase1_sample_slate.json) · [Inspect one saved decision](docs/examples/dallas-minnesota.json)

From the repository root, run these commands with Python 3.11 or later. The replay uses the standard library and needs no API keys.

```sh
python main.py validate-fixture
python main.py replay
```

The fixture produces **5 BET, 2 LEAN and 5 SKIP** decisions. Open `reports/phase1_replay_report.md` for the tables or `reports/phase1_replay_report.json` for the underlying scores. These are simulated decisions. The sample is too small to establish predictive accuracy or profitability.

### Why the model passed on Minnesota

For Dallas at Minnesota, the model gave Minnesota a **54.67%** chance of winning. The reference price of −125 implied **55.56%**. Even a team favored to win can be priced too high.

| What the replay checked | Result |
| --- | --- |
| Model edge at the reference price | −0.88 percentage points, calculated before display rounding |
| Reference price against the best quote | −125 versus −102, outside the allowed gap |
| Source quality | 26.77%, below the 48% minimum |
| Expected value | −1.59% |

The [decision rules](nba_oracle/predictor.py) recorded all four reasons for **SKIP**. A [regression test](tests/test_offline_replay.py) compares the saved example to a fresh report.

## Keeping the evaluation honest

[Snapshot validation](nba_oracle/snapshots.py) rejects future source timestamps and future market quotes. Changing the recorded winner or closing price must leave the pregame decision unchanged.

A separate [grading correction](https://github.com/aryanraokulkarni03-a11y/nba-oracle/commit/175adc6edb331209d528059135cfb001c8589cff) excluded synthetic test runs from live outcome grading. Its [regression test](tests/test_phase3_outcomes.py#L148) puts both kinds of run in the same temporary directory and checks which one gets graded.

## Test the full project

Use a fresh checkout and an activated Python virtual environment for the full suite. The [FastAPI backend](nba_oracle/api/) and [React dashboard](dashboard/) are optional for replay.

```sh
python -m pip install -e .
python -m unittest discover -s tests
cd dashboard
npm ci --ignore-scripts
npm run build
```

The dashboard build uses Node.js 24. Live providers, remote storage, notifications and scheduling are outside this walkthrough.

[Phase history and runbooks](docs/status/phase-history.md) · [Project audit](docs/status/project-audit.md) · [System specification](docs/spec/master-spec.md)
