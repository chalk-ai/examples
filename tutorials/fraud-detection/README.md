# Build a fraud detection pipeline

Features that judge a card transaction in real time, and a backtest of three versions of a fraud
rule against labeled history. Everything runs on a Chalk branch.

The walkthrough, with setup and the output of each step, is the
[tutorial in the Chalk docs](https://docs.chalk.ai/docs/fraud-tutorial).

## Starter files

Copy these into a Chalk project made with `chalk init`:

| File | Role |
| --- | --- |
| `generate_data.py` | Generates `data/users.csv`, `data/accounts.csv` and `data/transactions.csv`: 1,000 fictional customers and about 86,000 card purchases, some of them labeled as fraud |
| `upload_data.py` | Uploads the CSV files to Chalk as datasets and saves their IDs in `data/dataset_ids.json` |
| `score.py` | Scores one transaction with the Python client |
| `backtest.py` | Scores every labeled transaction as of the moment it happened, and reports how much fraud the rule catches |
| `cleanup.py` | Deletes the datasets |
| `src/*.chalk.sql` | SQL resolvers that read the uploaded datasets |
| `src/risk_vendor.py` | A mock risk-scoring vendor |

You write `src/feature_sets.py`, `src/resolvers.py` and `tests/test_resolvers.py` as you follow the
tutorial. `steps/` holds each of them as it stands at the end of a step, if you would rather copy
than edit.

Add these lines to your project's `.chalkignore`, so `chalk apply` does not import the scripts:

```text
data/
tests/
steps/
generate_data.py
upload_data.py
score.py
backtest.py
cleanup.py
```

## Quick start

```bash
uv run python generate_data.py
uv run python upload_data.py
cp steps/step-8-rule-v3/src/*.py src/
chalk apply --branch fraud-tutorial
uv run python backtest.py
uv run python cleanup.py
chalk branch delete fraud-tutorial
```
